import uuid

from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.facilities.models import ParkingFacility
from apps.parking.models import ParkingSlot
from apps.vehicles.models import Vehicle


def generate_booking_ref() -> str:
    return f"SP-{uuid.uuid4().hex[:8].upper()}"


class Reservation(TimeStampedModel):
    """Customer parking slot reservation with concurrency-safe locking."""

    STATUS_CHOICES = [
        ("PENDING_PAYMENT", "Pending Payment"),
        ("CONFIRMED", "Confirmed"),
        ("ACTIVE", "Active / Checked In"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
        ("EXPIRED", "Expired"),
    ]

    booking_reference = models.CharField(max_length=32, unique=True, default=generate_booking_ref, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservations")
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="reservations")
    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE, related_name="reservations")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name="reservations")
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(db_index=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="PENDING_PAYMENT", db_index=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=8, default="USD")
    qr_token = models.CharField(max_length=128, unique=True, blank=True, default="")
    cancellation_reason = models.TextField(blank=True, default="")
    cancelled_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "sp_reservations"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slot", "status", "start_time", "end_time"]),
            models.Index(fields=["user", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.booking_reference} ({self.slot.slot_code} - {self.status})"
