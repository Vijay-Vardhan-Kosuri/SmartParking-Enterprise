import hashlib
import hmac
import math
import uuid
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.parking.models import ParkingRate, ParkingSlot
from apps.reservations.models import Reservation

ACTIVE_BOOKING_STATUSES = ("PENDING_PAYMENT", "CONFIRMED", "ACTIVE")


def compute_reservation_amount(facility_id, slot_type: str, start_time, end_time) -> Decimal:
    """Calculate reservation fee based on ParkingRate or default hourly rate."""
    duration_hours = Decimal(str(max(1, math.ceil((end_time - start_time).total_seconds() / 3600))))
    rate = ParkingRate.objects.filter(facility_id=facility_id, slot_type=slot_type, is_active=True).first()
    hourly = rate.hourly_rate if rate else Decimal("5.00")
    amount = hourly * duration_hours
    if rate and rate.daily_max_rate and duration_hours <= 24:
        amount = min(amount, rate.daily_max_rate)
    return amount.quantize(Decimal("0.01"))


def generate_signed_qr_token(booking_reference: str) -> str:
    """Create an HMAC-signed QR verification token."""
    nonce = uuid.uuid4().hex[:12]
    payload = f"{booking_reference}:{nonce}"
    sig = hmac.new(
        settings.QR_SIGNING_SECRET.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:16]
    return f"{payload}:{sig}"


@transaction.atomic
def create_reservation_atomic(
    *,
    user,
    slot_id,
    vehicle,
    start_time,
    end_time,
    notes: str = "",
) -> Reservation:
    """
    Create a reservation inside an atomic transaction with row-level locking
    to prevent double booking under concurrent requests.
    """
    if end_time <= start_time:
        raise ValidationError("End time must be after start time.")
    if start_time < timezone.now() - timedelta(minutes=5):
        raise ValidationError("Start time cannot be in the past.")

    slot = ParkingSlot.objects.select_for_update().select_related("facility").get(id=slot_id)
    if not slot.is_active or slot.status in ("MAINTENANCE", "DAMAGED"):
        raise ValidationError("Selected parking slot is currently unavailable for booking.")

    overlapping = Reservation.objects.filter(
        slot=slot,
        status__in=ACTIVE_BOOKING_STATUSES,
        start_time__lt=end_time,
        end_time__gt=start_time,
    ).exists()
    if overlapping:
        raise ValidationError("This parking slot is already reserved for the selected time window.")

    total_amount = compute_reservation_amount(slot.facility_id, slot.slot_type, start_time, end_time)
    reservation = Reservation(
        user=user,
        facility=slot.facility,
        slot=slot,
        vehicle=vehicle,
        start_time=start_time,
        end_time=end_time,
        status="PENDING_PAYMENT",
        total_amount=total_amount,
        expires_at=timezone.now() + timedelta(minutes=15),
        notes=notes,
    )
    reservation.qr_token = generate_signed_qr_token(reservation.booking_reference)
    reservation.save()
    return reservation


@transaction.atomic
def extend_reservation_atomic(reservation_id, extra_minutes: int) -> Reservation:
    """Extend an existing confirmed/active reservation if no conflict exists."""
    if extra_minutes < 15 or extra_minutes > 720:
        raise ValidationError("Extension must be between 15 and 720 minutes.")

    reservation = Reservation.objects.select_for_update().select_related("slot", "facility").get(id=reservation_id)
    if reservation.status not in ("CONFIRMED", "ACTIVE"):
        raise ValidationError("Only confirmed or active reservations can be extended.")

    new_end_time = reservation.end_time + timedelta(minutes=extra_minutes)
    conflict = (
        Reservation.objects.filter(
            slot=reservation.slot,
            status__in=ACTIVE_BOOKING_STATUSES,
            start_time__lt=new_end_time,
            end_time__gt=reservation.end_time,
        )
        .exclude(id=reservation.id)
        .exists()
    )
    if conflict:
        raise ValidationError("Cannot extend reservation: slot is booked for the next window.")

    extra_cost = compute_reservation_amount(
        reservation.facility_id,
        reservation.slot.slot_type,
        reservation.end_time,
        new_end_time,
    )
    reservation.end_time = new_end_time
    reservation.total_amount += extra_cost
    reservation.save(update_fields=["end_time", "total_amount", "updated_at"])
    return reservation


@transaction.atomic
def cancel_reservation_atomic(reservation_id, reason: str = "") -> Reservation:
    """Cancel a reservation and release slot if applicable."""
    reservation = Reservation.objects.select_for_update().select_related("slot").get(id=reservation_id)
    if reservation.status in ("COMPLETED", "CANCELLED", "EXPIRED"):
        raise ValidationError(f"Cannot cancel a reservation in {reservation.status} state.")

    reservation.status = "CANCELLED"
    reservation.cancellation_reason = reason
    reservation.cancelled_at = timezone.now()
    reservation.save(update_fields=["status", "cancellation_reason", "cancelled_at", "updated_at"])
    if reservation.slot.status == "RESERVED":
        reservation.slot.status = "AVAILABLE"
        reservation.slot.save(update_fields=["status", "updated_at"])
    return reservation
