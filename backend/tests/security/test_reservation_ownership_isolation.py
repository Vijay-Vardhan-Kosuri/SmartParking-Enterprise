from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.reservations.services import create_reservation_atomic


@pytest.mark.security
def test_customer_cannot_cancel_another_customers_reservation(auth_client, make_user, sample_facility):
    _, _, slot = sample_facility
    victim = make_user("victim_r@smartparking.city", role="CUSTOMER")
    start = timezone.now() + timedelta(hours=1)
    res = create_reservation_atomic(
        user=victim, slot_id=slot.id, vehicle=None, start_time=start, end_time=start + timedelta(hours=1)
    )
    attacker, _ = auth_client("attacker_r@smartparking.city", role="CUSTOMER")
    resp = attacker.post(reverse("reservations-cancel", args=[res.id]), {"reason": "Hijack"}, format="json")
    assert resp.status_code in (403, 404)
