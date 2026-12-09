from datetime import timedelta

import pytest
from django.utils import timezone

from apps.parking.models import ParkingRate, ParkingSlot
from apps.reservations.services import compute_reservation_amount


@pytest.mark.unit
def test_rate_calculation_for_premium_slot(sample_facility):
    facility, zone, _ = sample_facility
    slot = ParkingSlot.objects.create(facility=facility, zone=zone, slot_code="T-06", slot_type="PREMIUM")
    ParkingRate.objects.get_or_create(
        facility=facility,
        slot_type="PREMIUM",
        defaults={"hourly_rate": "8.00", "overtime_hourly_rate": "12.00"},
    )
    start = timezone.now()
    amt = compute_reservation_amount(facility.id, slot.slot_type, start, start + timedelta(hours=3))
    assert amt > 0
