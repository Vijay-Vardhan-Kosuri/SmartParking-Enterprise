from datetime import timedelta

import pytest
from django.utils import timezone

from apps.payments.services import process_sandbox_payment
from apps.reservations.services import create_reservation_atomic
from apps.sessions.services import check_in_vehicle, check_out_vehicle, verify_qr_token


@pytest.mark.integration
def test_qr_verification_and_entry_exit_lifecycle(make_user, sample_facility):
    _, _, slot = sample_facility
    customer = make_user("driver_qr@smartparking.city", role="CUSTOMER")
    operator = make_user("op_qr@smartparking.city", role="PARKING_OPERATOR")

    start = timezone.now() + timedelta(minutes=10)
    end = start + timedelta(hours=2)
    res = create_reservation_atomic(user=customer, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)
    process_sandbox_payment(reservation_id=res.id, user=customer)
    res.refresh_from_db()

    valid, matched_res, _ = verify_qr_token(qr_token=res.qr_token, scanned_by=operator)
    assert valid is True
    assert matched_res.id == res.id

    session = check_in_vehicle(reservation_id=res.id, operator=operator, vehicle_plate="KA01AB1234")
    assert session.status == "ACTIVE"
    slot.refresh_from_db()
    assert slot.status == "OCCUPIED"

    completed = check_out_vehicle(session_id=session.id, operator=operator)
    assert completed.status == "COMPLETED"
    slot.refresh_from_db()
    res.refresh_from_db()
    assert slot.status == "AVAILABLE"
    assert res.status == "COMPLETED"
