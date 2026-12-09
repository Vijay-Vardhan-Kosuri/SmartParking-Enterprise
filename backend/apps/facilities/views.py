from rest_framework import permissions, viewsets

from apps.audit.services import log_audit_event
from apps.facilities.models import FacilityStaff, OperatingHours, ParkingFacility
from apps.facilities.serializers import (
    FacilityStaffSerializer,
    OperatingHoursSerializer,
    ParkingFacilitySerializer,
)
from apps.rbac.permissions import HasPermission


class ParkingFacilityViewSet(viewsets.ModelViewSet):
    queryset = ParkingFacility.objects.prefetch_related("operating_hours", "slots").all()
    serializer_class = ParkingFacilitySerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "facilities.view",
        "retrieve": "facilities.view",
        "create": "facilities.manage",
        "update": "facilities.manage",
        "partial_update": "facilities.manage",
        "destroy": "facilities.manage",
    }
    filterset_fields = ["city", "is_active", "is_24_hours"]
    search_fields = ["name", "code", "address", "city"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.primary_role in ("PARKING_ADMIN", "PARKING_OPERATOR", "SECURITY_OFFICER"):
            assigned_ids = FacilityStaff.objects.filter(user=user, is_active=True).values_list("facility_id", flat=True)
            if assigned_ids:
                return qs.filter(id__in=assigned_ids)
        return qs

    def perform_create(self, serializer):
        facility = serializer.save(created_by=self.request.user)
        log_audit_event(
            actor=self.request.user,
            action="FACILITY_CREATED",
            resource_type="ParkingFacility",
            resource_id=str(facility.id),
            details={"name": facility.name, "code": facility.code},
            request=self.request,
        )

    def perform_update(self, serializer):
        facility = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="FACILITY_UPDATED",
            resource_type="ParkingFacility",
            resource_id=str(facility.id),
            details={"name": facility.name},
            request=self.request,
        )


class OperatingHoursViewSet(viewsets.ModelViewSet):
    queryset = OperatingHours.objects.select_related("facility").all()
    serializer_class = OperatingHoursSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "facilities.view",
        "retrieve": "facilities.view",
        "create": "facilities.manage",
        "update": "facilities.manage",
        "partial_update": "facilities.manage",
        "destroy": "facilities.manage",
    }
    filterset_fields = ["facility", "day_of_week"]


class FacilityStaffViewSet(viewsets.ModelViewSet):
    queryset = FacilityStaff.objects.select_related("facility", "user").all()
    serializer_class = FacilityStaffSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "facilities.view",
        "retrieve": "facilities.view",
        "create": "facilities.assign_staff",
        "update": "facilities.assign_staff",
        "partial_update": "facilities.assign_staff",
        "destroy": "facilities.assign_staff",
    }
    filterset_fields = ["facility", "staff_role", "is_active"]

    def perform_create(self, serializer):
        staff = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="FACILITY_STAFF_ASSIGNED",
            resource_type="FacilityStaff",
            resource_id=str(staff.id),
            details={"facility": str(staff.facility_id), "user": staff.user.email, "role": staff.staff_role},
            request=self.request,
        )
