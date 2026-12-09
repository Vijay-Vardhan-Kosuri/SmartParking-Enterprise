from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_available_slots_excludes_reserved_slot(auth_client, sample_facility):
    facility, _, slot = sample_facility
    client, _ = auth_client("avail@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=2)).isoformat()
    end = (timezone.now() + timedelta(hours=4)).isoformat()
    before = client.get(
        reverse("reservations-available-slots"), {"facility": str(facility.id), "start_time": start, "end_time": end}
    )
    assert before.status_code == 200
    assert len(before.data) == 1
    client.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    after = client.get(
        reverse("reservations-available-slots"), {"facility": str(facility.id), "start_time": start, "end_time": end}
    )
    assert len(after.data) == 0
