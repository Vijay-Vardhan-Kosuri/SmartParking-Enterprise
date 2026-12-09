from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.payments.services import process_sandbox_payment
from apps.reservations.services import create_reservation_atomic
from apps.sessions.services import check_in_vehicle, check_out_vehicle


@pytest.mark.unit
def test_late_checkout_calculates_overtime_fee(make_user, sample_facility):
    _, _, slot = sample_facility
    cust = make_user("late_c@smartparking.city", role="CUSTOMER")
    op = make_user("late_op@smartparking.city", role="PARKING_OPERATOR")
    start = timezone.now() - timedelta(minutes=2)
    end = start + timedelta(hours=1)
    res = create_reservation_atomic(user=cust, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)
    process_sandbox_payment(reservation_id=res.id, user=cust)
    sess = check_in_vehicle(reservation_id=res.id, operator=op)
    # Force reservation end_time 45 minutes in the past (grace is 15m -> 1h overtime @ $10)
    res.end_time = timezone.now() - timedelta(minutes=45)
    res.save(update_fields=["end_time"])
    out = check_out_vehicle(session_id=sess.id, operator=op)
    assert out.late_minutes >= 44
    assert out.overtime_fee == Decimal("10.00")
