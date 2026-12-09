from datetime import timedelta

import pytest
from django.utils import timezone

from apps.analytics.services import get_peak_hours_distribution
from apps.reservations.services import create_reservation_atomic


@pytest.mark.unit
def test_peak_hours_distribution_groups_by_hour(make_user, sample_facility):
    _, _, slot = sample_facility
    user = make_user("peak@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=2)).replace(minute=0, second=0, microsecond=0)
    create_reservation_atomic(
        user=user, slot_id=slot.id, vehicle=None, start_time=start, end_time=start + timedelta(hours=1)
    )
    dist = get_peak_hours_distribution()
    assert len(dist) >= 1
    assert any(item["hour"] == start.hour and item["bookings"] >= 1 for item in dist)
