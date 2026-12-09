from datetime import timedelta

import pytest
from django.utils import timezone

from apps.notifications.models import Notification
from apps.notifications.tasks import send_expiry_reminders
from apps.reservations.services import create_reservation_atomic


@pytest.mark.unit
def test_send_expiry_reminders_notifies_active_expiring_bookings(make_user, sample_facility):
    _, _, slot = sample_facility
    user = make_user("rem@smartparking.city", role="CUSTOMER")
    start = timezone.now()
    end = start + timedelta(minutes=20)
    res = create_reservation_atomic(user=user, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)
    res.status = "ACTIVE"
    res.save(update_fields=["status"])

    count = send_expiry_reminders()
    assert count == 1
    assert Notification.objects.filter(user=user, category="REMINDER").exists()
