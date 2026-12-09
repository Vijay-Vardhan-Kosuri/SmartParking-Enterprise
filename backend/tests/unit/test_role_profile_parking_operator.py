import pytest

from apps.rbac.services import get_user_role_codes


@pytest.mark.unit
def test_parking_operator_role_code_assigned_on_creation(make_user):
    user = make_user("role_3@smartparking.city", role="PARKING_OPERATOR")
    assert "PARKING_OPERATOR" in get_user_role_codes(user)
    assert user.primary_role == "PARKING_OPERATOR"
