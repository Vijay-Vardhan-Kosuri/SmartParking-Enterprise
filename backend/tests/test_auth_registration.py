import pytest
from django.urls import reverse

from apps.accounts.models import EmailVerificationToken, User


@pytest.mark.api
def test_customer_registration_creates_user_and_tokens(api_client, db):
    url = reverse("auth-register")
    payload = {
        "email": "newdriver@smartparking.city",
        "full_name": "Alex Driver",
        "phone_number": "+919876543210",
        "password": "StrongPassword!2026",
        "password_confirm": "StrongPassword!2026",
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 201
    assert response.data["user"]["email"] == "newdriver@smartparking.city"
    assert response.data["user"]["primary_role"] == "CUSTOMER"
    assert "access" in response.data["tokens"]
    assert "refresh" in response.data["tokens"]
    assert User.objects.filter(email="newdriver@smartparking.city").exists()
    assert EmailVerificationToken.objects.filter(user__email="newdriver@smartparking.city").exists()


@pytest.mark.api
def test_registration_rejects_mismatched_passwords(api_client, db):
    url = reverse("auth-register")
    payload = {
        "email": "mismatch@smartparking.city",
        "full_name": "Mismatch User",
        "phone_number": "+919876543211",
        "password": "StrongPassword!2026",
        "password_confirm": "DifferentPass!2026",
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 400
    assert not User.objects.filter(email="mismatch@smartparking.city").exists()
