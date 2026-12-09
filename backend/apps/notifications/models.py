from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Notification(TimeStampedModel):
    """In-app, email, and optional SMS notification record."""

    CATEGORY_CHOICES = [
        ("BOOKING", "Booking"),
        ("PAYMENT", "Payment"),
        ("REFUND", "Refund"),
        ("ENTRY_EXIT", "Entry & Exit"),
        ("REMINDER", "Expiry Reminder"),
        ("ADMIN_ALERT", "Admin Alert"),
    ]

    CHANNEL_CHOICES = [
        ("IN_APP", "In-App"),
        ("EMAIL", "Email"),
        ("SMS", "SMS"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES, default="BOOKING")
    channel = models.CharField(max_length=16, choices=CHANNEL_CHOICES, default="IN_APP")
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_notifications"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "is_read"])]
