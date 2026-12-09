from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_customer_creates_reservation_and_fetches_qr(auth_client, sample_facility):
    _, _, slot = sample_facility
    client, _ = auth_client("res_api@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=1)).isoformat()
    end = (timezone.now() + timedelta(hours=3)).isoformat()
    resp = client.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    assert resp.status_code == 201
    qr = client.get(reverse("reservations-qr-code", args=[resp.data["id"]]))
    assert qr.status_code == 200
    assert qr.data["qr_image_base64"].startswith("data:image/png;base64,")
