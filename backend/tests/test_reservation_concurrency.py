from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.reservations.services import create_reservation_atomic, extend_reservation_atomic


@pytest.mark.integration
def test_double_booking_same_slot_overlapping_time_is_prevented(make_user, sample_facility):
    _, _, slot = sample_facility
    user1 = make_user("driver1@smartparking.city", role="CUSTOMER")
    user2 = make_user("driver2@smartparking.city", role="CUSTOMER")

    start = timezone.now() + timedelta(hours=1)
    end = start + timedelta(hours=2)

    res1 = create_reservation_atomic(user=user1, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)
    assert res1.status == "PENDING_PAYMENT"
    assert res1.total_amount > 0

    # Overlapping window must raise ValidationError
    with pytest.raises(ValidationError, match="already reserved"):
        create_reservation_atomic(
            user=user2,
            slot_id=slot.id,
            vehicle=None,
            start_time=start + timedelta(minutes=30),
            end_time=end + timedelta(minutes=30),
        )

    # Non-overlapping window succeeds
    res2 = create_reservation_atomic(
        user=user2,
        slot_id=slot.id,
        vehicle=None,
        start_time=end,
        end_time=end + timedelta(hours=2),
    )
    assert res2.id != res1.id


@pytest.mark.unit
def test_extend_reservation_blocked_by_next_booking(make_user, sample_facility):
    _, _, slot = sample_facility
    user1 = make_user("ext1@smartparking.city", role="CUSTOMER")
    user2 = make_user("ext2@smartparking.city", role="CUSTOMER")

    start = timezone.now() + timedelta(hours=1)
    end = start + timedelta(hours=1)
    res1 = create_reservation_atomic(user=user1, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)
    res1.status = "CONFIRMED"
    res1.save(update_fields=["status"])

    create_reservation_atomic(
        user=user2, slot_id=slot.id, vehicle=None, start_time=end, end_time=end + timedelta(hours=1)
    )

    with pytest.raises(ValidationError, match="booked for the next window"):
        extend_reservation_atomic(res1.id, extra_minutes=60)
