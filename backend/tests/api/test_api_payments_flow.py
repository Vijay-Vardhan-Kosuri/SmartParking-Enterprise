from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_sandbox_payment_and_failure_simulation(auth_client, sample_facility):
    _, _, slot = sample_facility
    client, _ = auth_client("pay_api@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=1)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    res = client.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    fail = client.post(
        reverse("payments-pay"), {"reservation": res.data["id"], "simulate_failure": True}, format="json"
    )
    assert fail.status_code == 402
    assert fail.data["status"] == "FAILED"
    ok = client.post(reverse("payments-pay"), {"reservation": res.data["id"]}, format="json")
    assert ok.status_code == 201
    assert ok.data["status"] == "SUCCEEDED"
