import base64
import io

import qrcode
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import send_notification
from apps.parking.models import ParkingSlot
from apps.rbac.permissions import HasPermission
from apps.reservations.models import Reservation
from apps.reservations.serializers import ReservationCreateSerializer, ReservationSerializer
from apps.reservations.services import (
    ACTIVE_BOOKING_STATUSES,
    cancel_reservation_atomic,
    create_reservation_atomic,
    extend_reservation_atomic,
)
from apps.vehicles.models import Vehicle


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.select_related("user", "facility", "slot", "vehicle").all()
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "reservations.view",
        "retrieve": "reservations.view",
        "create": "reservations.create",
        "cancel": "reservations.cancel",
        "extend": "reservations.extend",
        "qr_code": "reservations.view",
        "available_slots": "parking.view",
    }
    filterset_fields = ["facility", "status", "slot"]
    search_fields = ["booking_reference", "user__email", "vehicle__license_plate"]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role in (
            "SUPER_ADMIN",
            "PARKING_ADMIN",
            "PARKING_OPERATOR",
            "SECURITY_OFFICER",
            "FINANCE_MANAGER",
        ):
            return super().get_queryset()
        return super().get_queryset().filter(user=user)

    def create(self, request, *args, **kwargs):
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        vehicle = None
        if data.get("vehicle"):
            vehicle = Vehicle.objects.filter(id=data["vehicle"], owner=request.user).first()
            if not vehicle:
                return Response(
                    {"detail": "Vehicle not found or does not belong to you."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            reservation = create_reservation_atomic(
                user=request.user,
                slot_id=data["slot"],
                vehicle=vehicle,
                start_time=data["start_time"],
                end_time=data["end_time"],
                notes=data.get("notes", ""),
            )
        except ParkingSlot.DoesNotExist:
            return Response({"detail": "Parking slot not found."}, status=status.HTTP_404_NOT_FOUND)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=request.user,
            title="Reservation Created",
            message=f"Reservation {reservation.booking_reference} created for slot {reservation.slot.slot_code}.",
            category="BOOKING",
        )
        log_audit_event(
            actor=request.user,
            action="RESERVATION_CREATED",
            resource_type="Reservation",
            resource_id=str(reservation.id),
            details={"booking_reference": reservation.booking_reference},
            request=request,
        )
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        reservation = self.get_object()
        if reservation.user != request.user and request.user.primary_role not in ("SUPER_ADMIN", "PARKING_ADMIN"):
            return Response(
                {"detail": "You do not have permission to cancel this reservation."},
                status=status.HTTP_403_FORBIDDEN,
            )
        reason = request.data.get("reason", "Cancelled by user")
        try:
            updated = cancel_reservation_atomic(reservation.id, reason=reason)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=reservation.user,
            title="Reservation Cancelled",
            message=f"Reservation {reservation.booking_reference} has been cancelled.",
            category="BOOKING",
        )
        log_audit_event(
            actor=request.user,
            action="RESERVATION_CANCELLED",
            resource_type="Reservation",
            resource_id=str(updated.id),
            details={"reason": reason},
            request=request,
        )
        return Response(ReservationSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def extend(self, request, pk=None):
        reservation = self.get_object()
        if reservation.user != request.user and request.user.primary_role != "SUPER_ADMIN":
            return Response(
                {"detail": "You do not have permission to extend this reservation."},
                status=status.HTTP_403_FORBIDDEN,
            )
        extra_minutes = int(request.data.get("extra_minutes", 60))
        try:
            updated = extend_reservation_atomic(reservation.id, extra_minutes=extra_minutes)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ReservationSerializer(updated).data)

    @action(detail=True, methods=["get"], url_path="qr-code")
    def qr_code(self, request, pk=None):
        reservation = self.get_object()
        img = qrcode.make(reservation.qr_token)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        return Response(
            {
                "booking_reference": reservation.booking_reference,
                "qr_token": reservation.qr_token,
                "qr_image_base64": f"data:image/png;base64,{encoded}",
            }
        )

    @action(detail=False, methods=["get"], url_path="available-slots")
    def available_slots(self, request):
        facility_id = request.query_params.get("facility")
        start_time = request.query_params.get("start_time")
        end_time = request.query_params.get("end_time")
        slot_type = request.query_params.get("slot_type")

        qs = ParkingSlot.objects.filter(is_active=True).exclude(status__in=("MAINTENANCE", "DAMAGED"))
        if facility_id:
            qs = qs.filter(facility_id=facility_id)
        if slot_type:
            qs = qs.filter(slot_type=slot_type)
        if start_time and end_time:
            busy_slot_ids = Reservation.objects.filter(
                status__in=ACTIVE_BOOKING_STATUSES,
                start_time__lt=end_time,
                end_time__gt=start_time,
            ).values_list("slot_id", flat=True)
            qs = qs.exclude(id__in=busy_slot_ids)

        from apps.parking.serializers import ParkingSlotSerializer

        return Response(ParkingSlotSerializer(qs[:100], many=True).data)
