import uuid

from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.facilities.models import ParkingFacility


def generate_ticket_number() -> str:
    return f"TKT-{uuid.uuid4().hex[:8].upper()}"


class SupportTicket(TimeStampedModel):
    """Customer complaint or support request."""

    CATEGORY_CHOICES = [
        ("BOOKING", "Booking Issue"),
        ("PAYMENT", "Payment / Refund"),
        ("FACILITY", "Facility / Slot Condition"),
        ("SECURITY", "Security Concern"),
        ("OTHER", "Other"),
    ]

    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("URGENT", "Urgent"),
    ]

    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
        ("CLOSED", "Closed"),
    ]

    ticket_number = models.CharField(max_length=32, unique=True, default=generate_ticket_number)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="support_tickets")
    facility = models.ForeignKey(
        ParkingFacility, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets"
    )
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES, default="OTHER")
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="OPEN", db_index=True)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    admin_response = models.TextField(blank=True, default="")
    responded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="responded_tickets",
    )
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_support_tickets"
        ordering = ["-created_at"]
