from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Vehicle(TimeStampedModel):
    """Registered customer vehicle."""

    VEHICLE_TYPES = [
        ("SEDAN", "Sedan"),
        ("SUV", "SUV"),
        ("COMPACT", "Compact"),
        ("MOTORCYCLE", "Motorcycle"),
        ("EV", "Electric Vehicle"),
        ("TRUCK", "Light Truck / Van"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vehicles")
    license_plate = models.CharField(max_length=32, db_index=True)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES, default="SEDAN")
    make = models.CharField(max_length=80)
    model_name = models.CharField(max_length=80)
    color = models.CharField(max_length=40, blank=True, default="")
    is_ev = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "sp_vehicles"
        unique_together = ("owner", "license_plate")
        ordering = ["-is_default", "-created_at"]

    def save(self, *args, **kwargs):
        self.license_plate = self.license_plate.upper().strip()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.license_plate} ({self.make} {self.model_name})"
