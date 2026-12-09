from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.integration
def test_end_to_end_customer_booking_payment_gate_journey(api_client, sample_facility, make_user):
    _, _, slot = sample_facility
    reg = api_client.post(
        reverse("auth-register"),
        {
            "email": "journey@smartparking.city",
            "full_name": "Journey Driver",
            "phone_number": "+919800000001",
            "password": "StrongPassword!2026",
            "password_confirm": "StrongPassword!2026",
        },
        format="json",
    )
    assert reg.status_code == 201
    token = reg.data["tokens"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    veh = api_client.post(
        reverse("vehicles-list"),
        {"license_plate": "KA09AA1111", "vehicle_type": "SEDAN", "make": "Maruti", "model_name": "Swift"},
        format="json",
    )
    assert veh.status_code == 201

    start = (timezone.now() + timedelta(minutes=10)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    res = api_client.post(
        reverse("reservations-list"),
        {"slot": str(slot.id), "vehicle": veh.data["id"], "start_time": start, "end_time": end},
        format="json",
    )
    assert res.status_code == 201

    pay = api_client.post(reverse("payments-pay"), {"reservation": res.data["id"]}, format="json")
    assert pay.status_code == 201

    op = make_user("j_op@smartparking.city", role="PARKING_OPERATOR")
    api_client.force_authenticate(user=op)
    ci = api_client.post(
        reverse("parking-sessions-check-in"),
        {"reservation": res.data["id"], "vehicle_plate": "KA09AA1111"},
        format="json",
    )
    assert ci.status_code == 201
    co = api_client.post(reverse("parking-sessions-check-out", args=[ci.data["id"]]))
    assert co.status_code == 200
    assert co.data["status"] == "COMPLETED"
