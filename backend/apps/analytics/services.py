from django.db.models import Count
from django.db.models.functions import ExtractHour

from apps.reservations.models import Reservation


def get_peak_hours_distribution() -> list[dict[str, int]]:
    """Compute reservation count grouped by start hour (0-23)."""
    rows = (
        Reservation.objects.annotate(hour=ExtractHour("start_time"))
        .values("hour")
        .annotate(bookings=Count("id"))
        .order_by("hour")
    )
    return [{"hour": int(r["hour"]), "bookings": int(r["bookings"])} for r in rows]
