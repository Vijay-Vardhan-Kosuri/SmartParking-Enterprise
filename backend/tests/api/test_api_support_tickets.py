import pytest
from django.urls import reverse


@pytest.mark.api
def test_support_ticket_creation_and_admin_response(auth_client):
    cust, _ = auth_client("tkt_c@smartparking.city", role="CUSTOMER")
    tkt = cust.post(
        reverse("support-tickets-list"),
        {
            "category": "PAYMENT",
            "priority": "HIGH",
            "subject": "Double charge inquiry",
            "description": "Please verify my latest transaction.",
        },
        format="json",
    )
    assert tkt.status_code == 201
    admin, _ = auth_client("tkt_a@smartparking.city", role="SUPER_ADMIN")
    resp = admin.post(
        reverse("support-tickets-respond", args=[tkt.data["id"]]),
        {
            "admin_response": "Verified only one charge was captured.",
            "status": "RESOLVED",
        },
        format="json",
    )
    assert resp.status_code == 200
    assert resp.data["status"] == "RESOLVED"
