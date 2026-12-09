import pytest

from apps.rbac.services import get_user_role_codes


@pytest.mark.unit
def test_security_officer_role_code_assigned_on_creation(make_user):
    user = make_user("role_5@smartparking.city", role="SECURITY_OFFICER")
    assert "SECURITY_OFFICER" in get_user_role_codes(user)
    assert user.primary_role == "SECURITY_OFFICER"
