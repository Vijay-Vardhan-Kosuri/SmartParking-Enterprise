import pytest
from django.urls import reverse


@pytest.mark.api
def test_password_reset_request_and_confirm(api_client, make_user):
    user = make_user("reset@smartparking.city", role="CUSTOMER")
    req = api_client.post(reverse("auth-password-reset"), {"email": "reset@smartparking.city"}, format="json")
    assert req.status_code == 200
    token = req.data["reset_token"]
    conf = api_client.post(
        reverse("auth-password-reset-confirm"), {"token": token, "new_password": "ResetPass!2026"}, format="json"
    )
    assert conf.status_code == 200
    user.refresh_from_db()
    assert user.check_password("ResetPass!2026")
