from django.db import transaction

from apps.rbac.models import Permission, Role, RolePermission, UserRole

ROLE_PERMISSION_MATRIX: dict[str, list[str]] = {
    "SUPER_ADMIN": [
        "users.view",
        "users.manage",
        "rbac.view",
        "rbac.manage",
        "facilities.view",
        "facilities.manage",
        "facilities.assign_staff",
        "parking.view",
        "parking.manage",
        "parking.update_occupancy",
        "parking.report_damage",
        "vehicles.view",
        "vehicles.manage",
        "reservations.view",
        "reservations.view_all",
        "reservations.create",
        "reservations.cancel",
        "reservations.extend",
        "payments.view",
        "payments.view_all",
        "payments.pay",
        "payments.refund",
        "payments.reconcile",
        "sessions.view",
        "sessions.checkin",
        "sessions.checkout",
        "sessions.verify_qr",
        "sessions.flag_suspicious",
        "notifications.view",
        "notifications.manage",
        "analytics.view_system",
        "analytics.view_facility",
        "analytics.view_financial",
        "analytics.export",
        "reviews.view",
        "reviews.create",
        "support.view",
        "support.create",
        "support.respond",
        "audit.view",
    ],
    "PARKING_ADMIN": [
        "facilities.view",
        "facilities.manage",
        "facilities.assign_staff",
        "parking.view",
        "parking.manage",
        "parking.update_occupancy",
        "parking.report_damage",
        "reservations.view",
        "reservations.view_all",
        "reservations.cancel",
        "sessions.view",
        "notifications.view",
        "analytics.view_facility",
        "analytics.export",
        "reviews.view",
        "support.view",
        "support.respond",
    ],
    "PARKING_OPERATOR": [
        "facilities.view",
        "parking.view",
        "parking.update_occupancy",
        "parking.report_damage",
        "reservations.view",
        "sessions.view",
        "sessions.checkin",
        "sessions.checkout",
        "sessions.verify_qr",
        "notifications.view",
    ],
    "CUSTOMER": [
        "facilities.view",
        "parking.view",
        "vehicles.view",
        "vehicles.manage",
        "reservations.view",
        "reservations.create",
        "reservations.cancel",
        "reservations.extend",
        "payments.view",
        "payments.pay",
        "sessions.view",
        "notifications.view",
        "reviews.view",
        "reviews.create",
        "support.view",
        "support.create",
    ],
    "SECURITY_OFFICER": [
        "facilities.view",
        "parking.view",
        "reservations.view",
        "sessions.view",
        "sessions.checkin",
        "sessions.checkout",
        "sessions.verify_qr",
        "sessions.flag_suspicious",
        "notifications.view",
    ],
    "FINANCE_MANAGER": [
        "facilities.view",
        "reservations.view",
        "reservations.view_all",
        "payments.view",
        "payments.view_all",
        "payments.refund",
        "payments.reconcile",
        "analytics.view_financial",
        "analytics.export",
        "notifications.view",
    ],
}

ROLE_NAMES = {
    "SUPER_ADMIN": "Super Admin",
    "PARKING_ADMIN": "Parking Administrator",
    "PARKING_OPERATOR": "Parking Operator / Attendant",
    "CUSTOMER": "Customer / Driver",
    "SECURITY_OFFICER": "Security / Gate Officer",
    "FINANCE_MANAGER": "Finance Manager",
}


@transaction.atomic
def ensure_default_rbac() -> None:
    """Seed all default roles and permissions idempotently."""
    all_codes = sorted({code for codes in ROLE_PERMISSION_MATRIX.values() for code in codes})
    perm_map: dict[str, Permission] = {}
    for code in all_codes:
        module = code.split(".")[0]
        perm, _ = Permission.objects.get_or_create(
            code=code,
            defaults={"name": code.replace(".", " ").title(), "module": module},
        )
        perm_map[code] = perm

    for role_code, perm_codes in ROLE_PERMISSION_MATRIX.items():
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={"name": ROLE_NAMES.get(role_code, role_code), "is_system_role": True},
        )
        for p_code in perm_codes:
            RolePermission.objects.get_or_create(role=role, permission=perm_map[p_code])


def assign_role_to_user(user, role_code: str, assigned_by=None) -> UserRole:
    """Assign a role to a user, ensuring default RBAC records exist."""
    ensure_default_rbac()
    role = Role.objects.get(code=role_code)
    user_role, _ = UserRole.objects.update_or_create(
        user=user,
        role=role,
        defaults={"is_active": True, "assigned_by": assigned_by},
    )
    return user_role


def sync_primary_role(user, role_code: str, assigned_by=None) -> None:
    """Sync user's active role to match primary_role."""
    UserRole.objects.filter(user=user).update(is_active=False)
    assign_role_to_user(user, role_code, assigned_by=assigned_by)


def get_user_role_codes(user) -> list[str]:
    if not user or not user.is_authenticated:
        return []
    db_roles = list(UserRole.objects.filter(user=user, is_active=True).values_list("role__code", flat=True))
    if db_roles:
        return db_roles
    return [user.primary_role] if getattr(user, "primary_role", None) else []


def get_user_permission_codes(user) -> set[str]:
    if not user or not user.is_authenticated or not user.is_active:
        return set()
    if user.is_superuser or user.primary_role == "SUPER_ADMIN":
        return set(ROLE_PERMISSION_MATRIX["SUPER_ADMIN"])

    db_perms = set(
        Permission.objects.filter(
            permission_roles__role__role_users__user=user,
            permission_roles__role__role_users__is_active=True,
        ).values_list("code", flat=True)
    )
    if db_perms:
        return db_perms
    return set(ROLE_PERMISSION_MATRIX.get(user.primary_role, []))


def user_has_permission(user, permission_code: str) -> bool:
    return permission_code in get_user_permission_codes(user)
