import pytest

from apps.rbac.services import get_user_role_codes


@pytest.mark.unit
def test_customer_role_code_assigned_on_creation(make_user):
    user = make_user("role_4@smartparking.city", role="CUSTOMER")
    assert "CUSTOMER" in get_user_role_codes(user)
    assert user.primary_role == "CUSTOMER"
