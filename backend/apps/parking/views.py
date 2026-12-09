from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.parking.models import MaintenanceRecord, ParkingRate, ParkingSlot, ParkingZone
from apps.parking.serializers import (
    MaintenanceRecordSerializer,
    ParkingRateSerializer,
    ParkingSlotSerializer,
    ParkingZoneSerializer,
)
from apps.rbac.permissions import HasPermission


class ParkingZoneViewSet(viewsets.ModelViewSet):
    queryset = ParkingZone.objects.select_related("facility").all()
    serializer_class = ParkingZoneSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "parking.view",
        "retrieve": "parking.view",
        "create": "parking.manage",
        "update": "parking.manage",
        "partial_update": "parking.manage",
        "destroy": "parking.manage",
    }
    filterset_fields = ["facility", "floor_level", "is_active"]
    search_fields = ["name", "code"]


class ParkingSlotViewSet(viewsets.ModelViewSet):
    queryset = ParkingSlot.objects.select_related("facility", "zone").all()
    serializer_class = ParkingSlotSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "parking.view",
        "retrieve": "parking.view",
        "create": "parking.manage",
        "update": "parking.manage",
        "partial_update": "parking.manage",
        "destroy": "parking.manage",
        "update_status": "parking.update_occupancy",
        "bulk_generate": "parking.manage",
    }
    filterset_fields = ["facility", "zone", "slot_type", "status", "has_ev_charger", "is_active"]
    search_fields = ["slot_code"]

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        slot = self.get_object()
        new_status = request.data.get("status")
        valid_statuses = {choice[0] for choice in ParkingSlot.STATUS_CHOICES}
        if new_status not in valid_statuses:
            return Response(
                {"detail": f"Invalid status. Must be one of {sorted(valid_statuses)}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_status = slot.status
        slot.status = new_status
        slot.save(update_fields=["status", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="SLOT_STATUS_UPDATED",
            resource_type="ParkingSlot",
            resource_id=str(slot.id),
            details={"old_status": old_status, "new_status": new_status},
            request=request,
        )
        return Response(ParkingSlotSerializer(slot).data)

    @action(detail=False, methods=["post"], url_path="bulk-generate")
    def bulk_generate(self, request):
        facility_id = request.data.get("facility")
        zone_id = request.data.get("zone")
        prefix = request.data.get("prefix", "S")
        count = int(request.data.get("count", 10))
        slot_type = request.data.get("slot_type", "STANDARD")
        if count < 1 or count > 200:
            return Response(
                {"detail": "Count must be between 1 and 200."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        zone = ParkingZone.objects.filter(id=zone_id, facility_id=facility_id).first()
        if not zone:
            return Response(
                {"detail": "Valid facility and zone are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        created = []
        existing_count = ParkingSlot.objects.filter(zone=zone).count()
        for idx in range(1, count + 1):
            code = f"{prefix}-{existing_count + idx:03d}"
            slot, was_created = ParkingSlot.objects.get_or_create(
                facility_id=facility_id,
                slot_code=code,
                defaults={
                    "zone": zone,
                    "slot_type": slot_type,
                    "has_ev_charger": slot_type == "EV",
                },
            )
            if was_created:
                created.append(slot)
        return Response(
            {"created_count": len(created), "slots": ParkingSlotSerializer(created, many=True).data},
            status=status.HTTP_201_CREATED,
        )


class ParkingRateViewSet(viewsets.ModelViewSet):
    queryset = ParkingRate.objects.select_related("facility").all()
    serializer_class = ParkingRateSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "parking.view",
        "retrieve": "parking.view",
        "create": "parking.manage",
        "update": "parking.manage",
        "partial_update": "parking.manage",
        "destroy": "parking.manage",
    }
    filterset_fields = ["facility", "slot_type", "is_active"]


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceRecord.objects.select_related("slot", "reported_by").all()
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "parking.view",
        "retrieve": "parking.view",
        "create": "parking.report_damage",
        "update": "parking.manage",
        "partial_update": "parking.manage",
        "destroy": "parking.manage",
        "resolve": "parking.manage",
    }
    filterset_fields = ["slot", "severity", "status"]

    def perform_create(self, serializer):
        record = serializer.save(reported_by=self.request.user)
        record.slot.status = "MAINTENANCE"
        record.slot.save(update_fields=["status", "updated_at"])

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        record = self.get_object()
        record.status = "RESOLVED"
        record.resolved_at = timezone.now()
        record.save(update_fields=["status", "resolved_at", "updated_at"])
        record.slot.status = "AVAILABLE"
        record.slot.save(update_fields=["status", "updated_at"])
        return Response(MaintenanceRecordSerializer(record).data)
