import uuid

from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel
from apps.reservations.models import Reservation


def generate_txn_ref() -> str:
    return f"TXN-{uuid.uuid4().hex[:10].upper()}"


class Payment(TimeStampedModel):
    """Payment transaction record (PCI-safe: never stores card numbers or CVVs)."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SUCCEEDED", "Succeeded"),
        ("FAILED", "Failed"),
        ("REFUNDED", "Refunded"),
        ("PARTIALLY_REFUNDED", "Partially Refunded"),
    ]

    METHOD_CHOICES = [
        ("SANDBOX_CARD", "Sandbox Card"),
        ("SANDBOX_UPI", "Sandbox UPI"),
        ("SANDBOX_WALLET", "Sandbox Wallet"),
    ]

    transaction_reference = models.CharField(max_length=40, unique=True, default=generate_txn_ref, db_index=True)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name="payments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=8, default="USD")
    payment_method = models.CharField(max_length=24, choices=METHOD_CHOICES, default="SANDBOX_CARD")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    provider = models.CharField(max_length=40, default="sandbox")
    provider_transaction_id = models.CharField(max_length=100, blank=True, default="")
    card_last4 = models.CharField(max_length=4, blank=True, default="")
    failure_reason = models.CharField(max_length=255, blank=True, default="")
    paid_at = models.DateTimeField(null=True, blank=True)
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_payments"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["user", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.transaction_reference} ({self.amount} {self.currency} - {self.status})"


def generate_refund_ref() -> str:
    return f"REF-{uuid.uuid4().hex[:10].upper()}"


class Refund(TimeStampedModel):
    """Refund request and processing record."""

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PROCESSED", "Processed"),
        ("REJECTED", "Rejected"),
    ]

    refund_reference = models.CharField(max_length=40, unique=True, default=generate_refund_ref)
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name="refunds")
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="requested_refunds"
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="processed_refunds",
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sp_refunds"
        ordering = ["-created_at"]
