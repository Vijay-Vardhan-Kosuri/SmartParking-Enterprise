from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.facilities.models import ParkingFacility
from apps.parking.models import ParkingSlot
from apps.reservations.models import Reservation


class ParkingSession(TimeStampedModel):
    """Active or completed vehicle parking session between entry and exit."""

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("COMPLETED", "Completed"),
        ("OVERSTAY", "Overstay"),
        ("FLAGGED", "Flagged"),
    ]

    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE, related_name="parking_session")
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="parking_sessions")
    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE, related_name="parking_sessions")
    checked_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="checked_in_sessions",
    )
    checked_out_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="checked_out_sessions",
    )
    entry_time = models.DateTimeField()
    exit_time = models.DateTimeField(null=True, blank=True)
    vehicle_plate_observed = models.CharField(max_length=32, blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE", db_index=True)
    late_minutes = models.PositiveIntegerField(default=0)
    overtime_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    flagged_reason = models.TextField(blank=True, default="")

    class Meta:
        db_table = "sp_parking_sessions"
        ordering = ["-entry_time"]


class QRVerification(TimeStampedModel):
    """Audit record of every QR code scan at facility gates."""

    RESULT_CHOICES = [
        ("VALID", "Valid"),
        ("INVALID", "Invalid"),
        ("EXPIRED", "Expired"),
        ("FLAGGED", "Flagged"),
    ]

    reservation = models.ForeignKey(
        Reservation, on_delete=models.SET_NULL, null=True, blank=True, related_name="qr_verifications"
    )
    qr_token_scanned = models.CharField(max_length=255)
    scanned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="qr_scans"
    )
    scan_type = models.CharField(max_length=16, choices=[("ENTRY", "Entry"), ("EXIT", "Exit")])
    result = models.CharField(max_length=16, choices=RESULT_CHOICES, db_index=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "sp_qr_verifications"
        ordering = ["-created_at"]
