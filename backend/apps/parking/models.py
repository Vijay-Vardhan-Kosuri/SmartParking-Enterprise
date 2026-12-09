from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.facilities.models import ParkingFacility


class ParkingZone(TimeStampedModel):
    """Logical zone or floor within a parking facility."""

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="zones")
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    floor_level = models.IntegerField(default=0)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "sp_parking_zones"
        unique_together = ("facility", "code")
        ordering = ["facility", "floor_level", "code"]

    def __str__(self) -> str:
        return f"{self.facility.code}-{self.code} ({self.name})"


class ParkingSlot(TimeStampedModel):
    """Individual parking slot with type, status, and real-time occupancy."""

    SLOT_TYPES = [
        ("STANDARD", "Standard"),
        ("COMPACT", "Compact"),
        ("MOTORCYCLE", "Motorcycle"),
        ("EV", "Electric Vehicle"),
        ("ACCESSIBLE", "Accessible Parking"),
        ("PREMIUM", "Premium Parking"),
    ]

    STATUS_CHOICES = [
        ("AVAILABLE", "Available"),
        ("RESERVED", "Reserved"),
        ("OCCUPIED", "Occupied"),
        ("MAINTENANCE", "Maintenance"),
        ("DAMAGED", "Damaged"),
    ]

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="slots")
    zone = models.ForeignKey(ParkingZone, on_delete=models.CASCADE, related_name="slots")
    slot_code = models.CharField(max_length=32, db_index=True)
    slot_type = models.CharField(max_length=20, choices=SLOT_TYPES, default="STANDARD", db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="AVAILABLE", db_index=True)
    has_ev_charger = models.BooleanField(default=False)
    is_covered = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "sp_parking_slots"
        unique_together = ("facility", "slot_code")
        ordering = ["zone", "slot_code"]
        indexes = [
            models.Index(fields=["facility", "status", "is_active"]),
            models.Index(fields=["slot_type", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.facility.code}:{self.slot_code} [{self.slot_type} - {self.status}]"


class ParkingRate(TimeStampedModel):
    """Pricing policy per facility and slot type."""

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="rates")
    slot_type = models.CharField(max_length=20, choices=ParkingSlot.SLOT_TYPES)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    daily_max_rate = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    overtime_hourly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    grace_period_minutes = models.PositiveIntegerField(default=15)
    currency = models.CharField(max_length=8, default="USD")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "sp_parking_rates"
        unique_together = ("facility", "slot_type")

    def __str__(self) -> str:
        return f"{self.facility.code} {self.slot_type}: {self.hourly_rate}/hr"


class MaintenanceRecord(TimeStampedModel):
    """Tracks damaged or under-maintenance parking slots."""

    SEVERITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    ]

    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
    ]

    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE, related_name="maintenance_records")
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="reported_maintenance"
    )
    issue_title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="OPEN", db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_maintenance_records"
        ordering = ["-created_at"]
