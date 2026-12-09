import pytest

from apps.accounts.models import User


@pytest.mark.unit
def test_user_str_and_failed_login_reset(db):
    u = User.objects.create_user(email="u1@smartparking.city", password="Pass!1234", full_name="U One")
    assert "u1@smartparking.city" in str(u)
    u.record_failed_login()
    assert u.failed_login_attempts == 1
    u.reset_failed_logins()
    assert u.failed_login_attempts == 0
