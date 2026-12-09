from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.reservations.services import compute_reservation_amount


@pytest.mark.unit
def test_compute_reservation_amount_respects_daily_cap(sample_facility):
    facility, _, _ = sample_facility
    start = timezone.now()
    amt_2h = compute_reservation_amount(facility.id, "STANDARD", start, start + timedelta(hours=2))
    assert amt_2h == Decimal("10.00")
    amt_10h = compute_reservation_amount(facility.id, "STANDARD", start, start + timedelta(hours=10))
    assert amt_10h == Decimal("35.00")
