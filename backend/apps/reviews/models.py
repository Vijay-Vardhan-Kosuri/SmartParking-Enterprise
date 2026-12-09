from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.common.models import TimeStampedModel
from apps.facilities.models import ParkingFacility


class Review(TimeStampedModel):
    """Customer rating and review for a parking facility."""

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=150)
    comment = models.TextField()
    is_verified_stay = models.BooleanField(default=True)

    class Meta:
        db_table = "sp_reviews"
        unique_together = ("facility", "user")
        ordering = ["-created_at"]
