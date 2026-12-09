from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_security_officer_qr_verify_checkin_flag_checkout(auth_client, sample_facility):
    _, _, slot = sample_facility
    cust, _ = auth_client("cust_gate@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(minutes=5)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    res = cust.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    cust.post(reverse("payments-pay"), {"reservation": res.data["id"]}, format="json")

    sec, _ = auth_client("sec_gate@smartparking.city", role="SECURITY_OFFICER")
    ver = sec.post(reverse("parking-sessions-verify-qr"), {"qr_token": res.data["qr_token"]}, format="json")
    assert ver.status_code == 200
    assert ver.data["valid"] is True

    ci = sec.post(
        reverse("parking-sessions-check-in"),
        {"reservation": res.data["id"], "vehicle_plate": "DL01CA9999"},
        format="json",
    )
    assert ci.status_code == 201
    co = sec.post(reverse("parking-sessions-check-out", args=[ci.data["id"]]))
    assert co.status_code == 200
    assert co.data["status"] == "COMPLETED"
