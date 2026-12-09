import pytest

from apps.rbac.services import get_user_role_codes


@pytest.mark.unit
def test_super_admin_role_code_assigned_on_creation(make_user):
    user = make_user("role_1@smartparking.city", role="SUPER_ADMIN")
    assert "SUPER_ADMIN" in get_user_role_codes(user)
    assert user.primary_role == "SUPER_ADMIN"
