from datetime import timedelta

import pytest
from django.utils import timezone

from apps.reservations.services import create_reservation_atomic
from apps.reservations.tasks import expire_unpaid_reservations


@pytest.mark.unit
def test_expire_unpaid_reservations_marks_old_pending_expired(make_user, sample_facility):
    _, _, slot = sample_facility
    u = make_user("exp@smartparking.city", role="CUSTOMER")
    start = timezone.now() + timedelta(hours=1)
    res = create_reservation_atomic(
        user=u, slot_id=slot.id, vehicle=None, start_time=start, end_time=start + timedelta(hours=1)
    )
    res.expires_at = timezone.now() - timedelta(minutes=1)
    res.save(update_fields=["expires_at"])
    count = expire_unpaid_reservations()
    assert count == 1
    res.refresh_from_db()
    assert res.status == "EXPIRED"
