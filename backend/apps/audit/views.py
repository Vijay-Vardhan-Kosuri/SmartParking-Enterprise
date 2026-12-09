from rest_framework import permissions, viewsets

from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.rbac.permissions import HasPermission


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "audit.view"
    filterset_fields = ["action", "resource_type", "severity"]
    search_fields = ["actor_email", "action", "resource_type", "resource_id"]
