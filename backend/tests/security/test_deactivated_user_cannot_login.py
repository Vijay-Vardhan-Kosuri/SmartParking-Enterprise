import pytest
from django.urls import reverse


@pytest.mark.security
def test_deactivated_user_login_is_rejected(api_client, make_user):
    user = make_user("deact@smartparking.city", role="CUSTOMER")
    user.is_active = False
    user.save(update_fields=["is_active"])
    resp = api_client.post(
        reverse("auth-login"), {"email": "deact@smartparking.city", "password": "StrongPass123!"}, format="json"
    )
    assert resp.status_code == 400
