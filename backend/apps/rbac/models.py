from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Permission(TimeStampedModel):
    """Granular permission code in SmartParking RBAC."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=64, db_index=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "sp_permissions"
        ordering = ["module", "code"]

    def __str__(self) -> str:
        return self.code


class Role(TimeStampedModel):
    """Business role in SmartParking RBAC."""

    code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    is_system_role = models.BooleanField(default=True)
    permissions = models.ManyToManyField(Permission, through="RolePermission", related_name="roles")

    class Meta:
        db_table = "sp_roles"
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class RolePermission(TimeStampedModel):
    """Mapping between Role and Permission."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="permission_roles")

    class Meta:
        db_table = "sp_role_permissions"
        unique_together = ("role", "permission")


class UserRole(TimeStampedModel):
    """Assignment of a Role to a User."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_roles",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "sp_user_roles"
        unique_together = ("user", "role")
