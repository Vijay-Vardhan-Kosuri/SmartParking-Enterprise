from datetime import timedelta

import pytest
from django.utils import timezone

from apps.parking.models import ParkingSlot
from apps.reservations.services import create_reservation_atomic


@pytest.mark.integration
def test_booking_workflow_for_slot_batch_07(make_user, sample_facility):
    facility, zone, _ = sample_facility
    slot = ParkingSlot.objects.create(
        facility=facility, zone=zone, slot_code="INT-07", slot_type="EV", has_ev_charger=True
    )
    user = make_user("int_07@smartparking.city", role="CUSTOMER")
    start = timezone.now() + timedelta(hours=1)
    res = create_reservation_atomic(
        user=user, slot_id=slot.id, vehicle=None, start_time=start, end_time=start + timedelta(hours=2)
    )
    assert res.slot.slot_code == "INT-07"
    assert res.qr_token.startswith(res.booking_reference)
