from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class ParkingFacility(TimeStampedModel):
    """A physical parking garage, lot, or smart-city hub."""

    name = models.CharField(max_length=200, db_index=True)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_capacity = models.PositiveIntegerField(default=0)
    amenities = models.JSONField(default=list, blank=True)
    accessibility_features = models.JSONField(default=list, blank=True)
    image_url = models.URLField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    is_24_hours = models.BooleanField(default=True)
    contact_phone = models.CharField(max_length=30, blank=True, default="")
    contact_email = models.EmailField(blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_facilities",
    )

    class Meta:
        db_table = "sp_parking_facilities"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["city", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class OperatingHours(TimeStampedModel):
    """Daily operating schedule for a parking facility."""

    DAYS_OF_WEEK = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="operating_hours")
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    open_time = models.TimeField(null=True, blank=True)
    close_time = models.TimeField(null=True, blank=True)
    is_closed = models.BooleanField(default=False)

    class Meta:
        db_table = "sp_operating_hours"
        unique_together = ("facility", "day_of_week")
        ordering = ["day_of_week"]


class FacilityStaff(TimeStampedModel):
    """Assignment of Parking Admins, Operators, and Security Officers to a facility."""

    STAFF_ROLES = [
        ("PARKING_ADMIN", "Parking Administrator"),
        ("PARKING_OPERATOR", "Parking Operator"),
        ("SECURITY_OFFICER", "Security Officer"),
    ]

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="staff_assignments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="facility_assignments")
    staff_role = models.CharField(max_length=32, choices=STAFF_ROLES)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "sp_facility_staff"
        unique_together = ("facility", "user", "staff_role")
