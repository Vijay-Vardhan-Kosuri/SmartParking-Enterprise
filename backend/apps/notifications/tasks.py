from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.notifications.services import send_notification
from apps.reservations.models import Reservation


@shared_task
def send_expiry_reminders() -> int:
    """Notify customers whose active reservation ends within 30 minutes."""
    now = timezone.now()
    window_end = now + timedelta(minutes=30)
    upcoming = Reservation.objects.filter(status="ACTIVE", end_time__gte=now, end_time__lte=window_end).select_related(
        "user", "slot"
    )
    sent = 0
    for res in upcoming:
        send_notification(
            user=res.user,
            title="Parking Session Expiring Soon",
            message=f"Your booking {res.booking_reference} at slot {res.slot.slot_code} ends soon.",
            category="REMINDER",
        )
        sent += 1
    return sent
