import pytest
from django.urls import reverse

from apps.accounts.models import LoginHistory


@pytest.mark.security
def test_login_lockout_after_five_failed_attempts(api_client, make_user):
    user = make_user("locked@smartparking.city", role="CUSTOMER", password="CorrectPass!2026")
    url = reverse("auth-login")

    for _ in range(5):
        resp = api_client.post(url, {"email": "locked@smartparking.city", "password": "WrongPassword"}, format="json")
        assert resp.status_code == 400

    user.refresh_from_db()
    assert user.is_locked is True
    assert LoginHistory.objects.filter(email_attempted="locked@smartparking.city", success=False).count() == 5

    # Even with correct password, locked account cannot log in
    resp_locked = api_client.post(
        url, {"email": "locked@smartparking.city", "password": "CorrectPass!2026"}, format="json"
    )
    assert resp_locked.status_code == 400
