import pytest

from apps.rbac.services import ROLE_PERMISSION_MATRIX, get_user_permission_codes, user_has_permission


@pytest.mark.unit
def test_all_six_roles_present_in_matrix(make_user):
    assert len(ROLE_PERMISSION_MATRIX) == 6
    fin = make_user("mfin@smartparking.city", role="FINANCE_MANAGER")
    assert user_has_permission(fin, "payments.refund") is True
    assert user_has_permission(fin, "users.manage") is False
    assert "analytics.view_financial" in get_user_permission_codes(fin)
