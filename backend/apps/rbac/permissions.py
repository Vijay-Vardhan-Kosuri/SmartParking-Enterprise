from rest_framework import permissions

from apps.rbac.services import user_has_permission


class HasPermission(permissions.BasePermission):
    """
    DRF permission class enforcing granular RBAC permission codes.
    Views define `required_permission` (str) or `required_permission_map` (dict[action, str]).
    """

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated or not request.user.is_active:
            return False

        action = getattr(view, "action", None)
        perm_map = getattr(view, "required_permission_map", None)
        if perm_map and action in perm_map:
            required = perm_map[action]
        else:
            required = getattr(view, "required_permission", None)

        if not required:
            return True

        if isinstance(required, list | tuple | set):
            return any(user_has_permission(request.user, code) for code in required)
        return user_has_permission(request.user, required)


class IsSuperAdmin(permissions.BasePermission):
    """Restrict access strictly to Super Admins."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and (request.user.is_superuser or request.user.primary_role == "SUPER_ADMIN")
        )
