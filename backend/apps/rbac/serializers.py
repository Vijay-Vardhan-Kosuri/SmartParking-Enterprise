from rest_framework import serializers

from apps.rbac.models import Permission, Role, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)

    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "is_system_role", "permissions", "permission_codes"]


class UserRoleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = UserRole
        fields = ["id", "user", "user_email", "role", "role_code", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]
