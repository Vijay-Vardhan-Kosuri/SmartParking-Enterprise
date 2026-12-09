import pytest
from django.urls import reverse


@pytest.mark.api
def test_email_verification_flow(api_client, db):
    reg = api_client.post(
        reverse("auth-register"),
        {
            "email": "ver@smartparking.city",
            "full_name": "Verify User",
            "phone_number": "+919999999999",
            "password": "StrongPassword!2026",
            "password_confirm": "StrongPassword!2026",
        },
        format="json",
    )
    assert reg.status_code == 201
    token = reg.data["verification_token"]
    ver = api_client.post(reverse("auth-verify-email"), {"token": token}, format="json")
    assert ver.status_code == 200
