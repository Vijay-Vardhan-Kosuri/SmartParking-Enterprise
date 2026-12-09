from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.payments.services import (
    generate_invoice_pdf,
    process_refund_atomic,
    process_sandbox_payment,
)
from apps.reservations.services import create_reservation_atomic


@pytest.mark.integration
def test_sandbox_payment_confirms_reservation_and_generates_pdf_and_refund(make_user, sample_facility):
    _, _, slot = sample_facility
    customer = make_user("payer@smartparking.city", role="CUSTOMER")
    finance = make_user("finance@smartparking.city", role="FINANCE_MANAGER")

    start = timezone.now() + timedelta(hours=1)
    end = start + timedelta(hours=2)
    res = create_reservation_atomic(user=customer, slot_id=slot.id, vehicle=None, start_time=start, end_time=end)

    payment = process_sandbox_payment(reservation_id=res.id, user=customer, card_last4="4242")
    assert payment.status == "SUCCEEDED"
    res.refresh_from_db()
    slot.refresh_from_db()
    assert res.status == "CONFIRMED"
    assert slot.status == "RESERVED"

    pdf_bytes = generate_invoice_pdf(payment)
    assert pdf_bytes.startswith(b"%PDF")

    refund = process_refund_atomic(
        payment_id=payment.id, amount=Decimal(str(payment.amount)), reason="Trip cancelled", actor=finance
    )
    assert refund.status == "PROCESSED"
    payment.refresh_from_db()
    assert payment.status == "REFUNDED"
