import pytest
from django.urls import reverse


@pytest.mark.api
def test_password_change_validates_current_password(auth_client):
    client, user = auth_client("pwchg@smartparking.city", role="CUSTOMER")
    bad = client.post(
        reverse("auth-password-change"),
        {"current_password": "wrong", "new_password": "NewStrongPass!2026"},
        format="json",
    )
    assert bad.status_code == 400
    ok = client.post(
        reverse("auth-password-change"),
        {"current_password": "StrongPass123!", "new_password": "NewStrongPass!2026"},
        format="json",
    )
    assert ok.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewStrongPass!2026")
