from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.rbac.models import Permission, Role, RolePermission, UserRole
from apps.rbac.permissions import HasPermission
from apps.rbac.serializers import PermissionSerializer, RoleSerializer, UserRoleSerializer
from apps.rbac.services import assign_role_to_user, ensure_default_rbac


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "rbac.view",
        "retrieve": "rbac.view",
        "create": "rbac.manage",
        "update": "rbac.manage",
        "partial_update": "rbac.manage",
        "destroy": "rbac.manage",
        "seed": "rbac.manage",
        "assign_permissions": "rbac.manage",
    }

    @action(detail=False, methods=["post"])
    def seed(self, request):
        ensure_default_rbac()
        return Response({"detail": "Default RBAC roles and permissions synchronized."})

    @action(detail=True, methods=["post"], url_path="assign-permissions")
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        codes = request.data.get("permission_codes", [])
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create([RolePermission(role=role, permission=p) for p in perms])
        log_audit_event(
            actor=request.user,
            action="ROLE_PERMISSIONS_UPDATED",
            resource_type="Role",
            resource_id=str(role.id),
            details={"role": role.code, "permissions": list(perms.values_list("code", flat=True))},
            request=request,
        )
        return Response(RoleSerializer(role).data)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "rbac.view"


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = UserRole.objects.select_related("user", "role").all()
    serializer_class = UserRoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "rbac.view",
        "retrieve": "rbac.view",
        "create": "rbac.manage",
        "update": "rbac.manage",
        "partial_update": "rbac.manage",
        "destroy": "rbac.manage",
    }

    def create(self, request, *args, **kwargs):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        user_id = request.data.get("user")
        role_code = request.data.get("role_code")
        user = User.objects.filter(id=user_id).first()
        if not user or not role_code:
            return Response(
                {"detail": "Both user and role_code are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ur = assign_role_to_user(user, role_code, assigned_by=request.user)
        user.primary_role = role_code
        user.save(update_fields=["primary_role", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="USER_ROLE_ASSIGNED",
            resource_type="UserRole",
            resource_id=str(ur.id),
            details={"user": user.email, "role": role_code},
            request=request,
        )
        return Response(UserRoleSerializer(ur).data, status=status.HTTP_201_CREATED)
