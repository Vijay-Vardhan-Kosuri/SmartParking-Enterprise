import io
import uuid
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from apps.payments.models import Payment, Refund
from apps.reservations.models import Reservation


@transaction.atomic
def process_sandbox_payment(
    *,
    reservation_id,
    user,
    payment_method: str = "SANDBOX_CARD",
    card_last4: str = "4242",
    simulate_failure: bool = False,
) -> Payment:
    """Process a sandbox payment and confirm the reservation on success."""
    reservation = Reservation.objects.select_for_update().select_related("slot").get(id=reservation_id)
    if reservation.user != user and user.primary_role != "SUPER_ADMIN":
        raise ValidationError("You cannot pay for another user's reservation.")
    if reservation.status not in ("PENDING_PAYMENT", "CONFIRMED"):
        raise ValidationError(f"Reservation in {reservation.status} state cannot be paid.")

    if simulate_failure:
        return Payment.objects.create(
            reservation=reservation,
            user=user,
            amount=reservation.total_amount,
            currency=reservation.currency,
            payment_method=payment_method,
            status="FAILED",
            provider="sandbox",
            card_last4=card_last4[-4:] if card_last4 else "",
            failure_reason="Simulated sandbox card decline",
        )

    payment = Payment.objects.create(
        reservation=reservation,
        user=user,
        amount=reservation.total_amount,
        currency=reservation.currency,
        payment_method=payment_method,
        status="SUCCEEDED",
        provider="sandbox",
        provider_transaction_id=f"SBX-{uuid.uuid4().hex[:12].upper()}",
        card_last4=card_last4[-4:] if card_last4 else "",
        paid_at=timezone.now(),
    )
    reservation.status = "CONFIRMED"
    reservation.expires_at = None
    reservation.save(update_fields=["status", "expires_at", "updated_at"])
    if reservation.slot.status == "AVAILABLE":
        reservation.slot.status = "RESERVED"
        reservation.slot.save(update_fields=["status", "updated_at"])
    return payment


@transaction.atomic
def process_refund_atomic(*, payment_id, amount: Decimal, reason: str, actor) -> Refund:
    """Issue a full or partial refund for a succeeded payment."""
    payment = Payment.objects.select_for_update().get(id=payment_id)
    if payment.status not in ("SUCCEEDED", "PARTIALLY_REFUNDED"):
        raise ValidationError("Only succeeded payments can be refunded.")
    if amount <= 0 or amount > payment.amount:
        raise ValidationError("Invalid refund amount.")

    refund = Refund.objects.create(
        payment=payment,
        requested_by=payment.user,
        processed_by=actor,
        amount=amount,
        reason=reason,
        status="PROCESSED",
        processed_at=timezone.now(),
    )
    payment.status = "REFUNDED" if amount == payment.amount else "PARTIALLY_REFUNDED"
    payment.save(update_fields=["status", "updated_at"])
    return refund


def generate_invoice_pdf(payment: Payment) -> bytes:
    """Generate a PDF receipt/invoice for a payment."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"SmartParking Invoice {payment.transaction_reference}")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 750, "SmartParking Enterprise Receipt")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 720, f"Transaction Reference: {payment.transaction_reference}")
    pdf.drawString(50, 700, f"Booking Reference: {payment.reservation.booking_reference}")
    pdf.drawString(50, 680, f"Customer: {payment.user.full_name} ({payment.user.email})")
    pdf.drawString(50, 660, f"Facility: {payment.reservation.facility.name}")
    pdf.drawString(50, 640, f"Slot: {payment.reservation.slot.slot_code}")
    pdf.drawString(50, 620, f"Amount Paid: {payment.amount} {payment.currency}")
    pdf.drawString(50, 600, f"Payment Method: {payment.payment_method}")
    pdf.drawString(50, 580, f"Status: {payment.status}")
    pdf.drawString(50, 560, f"Paid At: {payment.paid_at or payment.created_at}")
    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
