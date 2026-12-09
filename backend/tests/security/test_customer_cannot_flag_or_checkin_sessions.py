import pytest
from django.urls import reverse


@pytest.mark.security
def test_customer_cannot_verify_qr_or_checkin(auth_client):
    client, _ = auth_client("cust_gate_blk@smartparking.city", role="CUSTOMER")
    assert client.post(reverse("parking-sessions-verify-qr"), {"qr_token": "abc"}, format="json").status_code == 403
    assert (
        client.post(
            reverse("parking-sessions-check-in"), {"reservation": "00000000-0000-0000-0000-000000000000"}, format="json"
        ).status_code
        == 403
    )
