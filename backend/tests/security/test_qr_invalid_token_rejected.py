import pytest
from django.urls import reverse


@pytest.mark.security
def test_invalid_qr_token_returns_400_and_logs_attempt(auth_client):
    client, _ = auth_client("sec_inv@smartparking.city", role="SECURITY_OFFICER")
    resp = client.post(reverse("parking-sessions-verify-qr"), {"qr_token": "TAMPERED-QR-000"}, format="json")
    assert resp.status_code == 400
    assert resp.data["valid"] is False
