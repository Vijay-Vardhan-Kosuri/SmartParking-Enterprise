from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import send_notification
from apps.rbac.permissions import HasPermission
from apps.reservations.models import Reservation
from apps.reservations.serializers import ReservationSerializer
from apps.sessions.models import ParkingSession, QRVerification
from apps.sessions.serializers import ParkingSessionSerializer, QRVerificationSerializer
from apps.sessions.services import check_in_vehicle, check_out_vehicle, verify_qr_token


class ParkingSessionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ParkingSession.objects.select_related("reservation", "facility", "slot").all()
    serializer_class = ParkingSessionSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "sessions.view",
        "retrieve": "sessions.view",
        "verify_qr": "sessions.verify_qr",
        "check_in": "sessions.checkin",
        "check_out": "sessions.checkout",
        "flag": "sessions.flag_suspicious",
    }
    filterset_fields = ["facility", "status"]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role in (
            "SUPER_ADMIN",
            "PARKING_ADMIN",
            "PARKING_OPERATOR",
            "SECURITY_OFFICER",
        ):
            return super().get_queryset()
        return super().get_queryset().filter(reservation__user=user)

    @action(detail=False, methods=["post"], url_path="verify-qr")
    def verify_qr(self, request):
        qr_token = request.data.get("qr_token", "")
        scan_type = request.data.get("scan_type", "ENTRY")
        valid, reservation, message = verify_qr_token(qr_token=qr_token, scanned_by=request.user, scan_type=scan_type)
        return Response(
            {
                "valid": valid,
                "message": message,
                "reservation": ReservationSerializer(reservation).data if reservation else None,
            },
            status=status.HTTP_200_OK if valid else status.HTTP_400_BAD_REQUEST,
        )

    @action(detail=False, methods=["post"], url_path="check-in")
    def check_in(self, request):
        reservation_id = request.data.get("reservation")
        plate = request.data.get("vehicle_plate", "")
        try:
            session = check_in_vehicle(reservation_id=reservation_id, operator=request.user, vehicle_plate=plate)
        except Reservation.DoesNotExist:
            return Response({"detail": "Reservation not found."}, status=status.HTTP_404_NOT_FOUND)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=session.reservation.user,
            title="Vehicle Checked In",
            message=f"Entry recorded at {session.facility.name}, slot {session.slot.slot_code}.",
            category="ENTRY_EXIT",
        )
        log_audit_event(
            actor=request.user,
            action="VEHICLE_CHECKED_IN",
            resource_type="ParkingSession",
            resource_id=str(session.id),
            request=request,
        )
        return Response(ParkingSessionSerializer(session).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="check-out")
    def check_out(self, request, pk=None):
        session = self.get_object()
        try:
            updated = check_out_vehicle(session_id=session.id, operator=request.user)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=updated.reservation.user,
            title="Vehicle Checked Out",
            message=f"Exit recorded from {updated.facility.name}. Overtime fee: {updated.overtime_fee}.",
            category="ENTRY_EXIT",
        )
        log_audit_event(
            actor=request.user,
            action="VEHICLE_CHECKED_OUT",
            resource_type="ParkingSession",
            resource_id=str(updated.id),
            details={"overtime_fee": str(updated.overtime_fee)},
            request=request,
        )
        return Response(ParkingSessionSerializer(updated).data)

    @action(detail=True, methods=["post"])
    def flag(self, request, pk=None):
        session = self.get_object()
        reason = request.data.get("reason", "Suspicious activity reported by gate officer")
        session.status = "FLAGGED"
        session.flagged_reason = reason
        session.save(update_fields=["status", "flagged_reason", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="SESSION_FLAGGED",
            resource_type="ParkingSession",
            resource_id=str(session.id),
            severity="WARNING",
            details={"reason": reason},
            request=request,
        )
        return Response(ParkingSessionSerializer(session).data)


class QRVerificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = QRVerification.objects.select_related("reservation", "scanned_by").all()
    serializer_class = QRVerificationSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "sessions.verify_qr"
