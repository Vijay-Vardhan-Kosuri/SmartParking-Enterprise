import pytest
from django.urls import reverse


@pytest.mark.security
def test_logout_blacklists_refresh_token(api_client, make_user):
    make_user("jbl@smartparking.city", role="CUSTOMER")
    login = api_client.post(
        reverse("auth-login"), {"email": "jbl@smartparking.city", "password": "StrongPass123!"}, format="json"
    )
    access = login.data["tokens"]["access"]
    refresh = login.data["tokens"]["refresh"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    out = api_client.post(reverse("auth-logout"), {"refresh": refresh}, format="json")
    assert out.status_code == 200
    ref = api_client.post(reverse("auth-token-refresh"), {"refresh": refresh}, format="json")
    assert ref.status_code == 401
