from celery import shared_task
from django.utils import timezone

from apps.reservations.models import Reservation


@shared_task
def expire_unpaid_reservations() -> int:
    """Expire pending reservations whose payment window has elapsed."""
    now = timezone.now()
    expired = Reservation.objects.filter(status="PENDING_PAYMENT", expires_at__lt=now)
    count = expired.update(status="EXPIRED", updated_at=now)
    return count
