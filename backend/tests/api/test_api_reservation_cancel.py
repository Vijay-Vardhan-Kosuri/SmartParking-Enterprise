from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_customer_can_cancel_own_reservation(auth_client, sample_facility):
    _, _, slot = sample_facility
    client, _ = auth_client("can_api@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=1)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    created = client.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    cancelled = client.post(
        reverse("reservations-cancel", args=[created.data["id"]]), {"reason": "Changed plans"}, format="json"
    )
    assert cancelled.status_code == 200
    assert cancelled.data["status"] == "CANCELLED"
