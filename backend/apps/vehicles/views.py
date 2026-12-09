from rest_framework import permissions, viewsets

from apps.rbac.permissions import HasPermission
from apps.vehicles.models import Vehicle
from apps.vehicles.serializers import VehicleSerializer


class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.select_related("owner").all()
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "vehicles.view",
        "retrieve": "vehicles.view",
        "create": "vehicles.manage",
        "update": "vehicles.manage",
        "partial_update": "vehicles.manage",
        "destroy": "vehicles.manage",
    }
    search_fields = ["license_plate", "make", "model_name"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return super().get_queryset().none()
        if user.primary_role in ("SUPER_ADMIN", "PARKING_ADMIN", "SECURITY_OFFICER"):
            return super().get_queryset()
        return super().get_queryset().filter(owner=user)

    def perform_create(self, serializer):
        if serializer.validated_data.get("is_default"):
            Vehicle.objects.filter(owner_id=self.request.user.pk).update(is_default=False)
        serializer.save(owner_id=self.request.user.pk)
