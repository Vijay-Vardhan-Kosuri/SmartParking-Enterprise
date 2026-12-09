import pytest

from apps.rbac.services import get_user_role_codes


@pytest.mark.unit
def test_finance_manager_role_code_assigned_on_creation(make_user):
    user = make_user("role_6@smartparking.city", role="FINANCE_MANAGER")
    assert "FINANCE_MANAGER" in get_user_role_codes(user)
    assert user.primary_role == "FINANCE_MANAGER"
