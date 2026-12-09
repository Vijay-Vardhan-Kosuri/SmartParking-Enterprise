import math
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.parking.models import ParkingRate
from apps.reservations.models import Reservation
from apps.sessions.models import ParkingSession, QRVerification


def verify_qr_token(*, qr_token: str, scanned_by, scan_type: str = "ENTRY") -> tuple[bool, Reservation | None, str]:
    """Validate a reservation QR token and log the verification attempt."""
    reservation = Reservation.objects.select_related("slot", "facility", "vehicle").filter(qr_token=qr_token).first()
    if not reservation:
        QRVerification.objects.create(
            qr_token_scanned=qr_token,
            scanned_by=scanned_by,
            scan_type=scan_type,
            result="INVALID",
            notes="No matching reservation found",
        )
        return False, None, "Invalid QR code."

    if reservation.status in ("CANCELLED", "EXPIRED"):
        QRVerification.objects.create(
            reservation=reservation,
            qr_token_scanned=qr_token,
            scanned_by=scanned_by,
            scan_type=scan_type,
            result="EXPIRED",
            notes=f"Reservation is {reservation.status}",
        )
        return False, reservation, f"Reservation is {reservation.status}."

    QRVerification.objects.create(
        reservation=reservation,
        qr_token_scanned=qr_token,
        scanned_by=scanned_by,
        scan_type=scan_type,
        result="VALID",
    )
    return True, reservation, "QR code verified."


@transaction.atomic
def check_in_vehicle(*, reservation_id, operator, vehicle_plate: str = "") -> ParkingSession:
    """Record vehicle entry and mark slot OCCUPIED."""
    reservation = Reservation.objects.select_for_update().select_related("slot", "facility").get(id=reservation_id)
    if reservation.status != "CONFIRMED":
        raise ValidationError("Only confirmed reservations can check in.")

    now = timezone.now()
    session = ParkingSession.objects.create(
        reservation=reservation,
        facility=reservation.facility,
        slot=reservation.slot,
        checked_in_by=operator,
        entry_time=now,
        vehicle_plate_observed=vehicle_plate.upper().strip(),
        status="ACTIVE",
    )
    reservation.status = "ACTIVE"
    reservation.save(update_fields=["status", "updated_at"])
    reservation.slot.status = "OCCUPIED"
    reservation.slot.save(update_fields=["status", "updated_at"])
    return session


@transaction.atomic
def check_out_vehicle(*, session_id, operator) -> ParkingSession:
    """Record vehicle exit, compute late-exit overtime fees, and free the slot."""
    session = (
        ParkingSession.objects.select_for_update().select_related("reservation", "slot", "facility").get(id=session_id)
    )
    if session.status not in ("ACTIVE", "OVERSTAY", "FLAGGED"):
        raise ValidationError("Session is already completed.")

    now = timezone.now()
    session.exit_time = now
    session.checked_out_by = operator

    rate = ParkingRate.objects.filter(
        facility=session.facility, slot_type=session.slot.slot_type, is_active=True
    ).first()
    grace = rate.grace_period_minutes if rate else 15
    overtime_hourly = rate.overtime_hourly_rate if rate else Decimal("8.00")

    if now > session.reservation.end_time:
        diff_minutes = int((now - session.reservation.end_time).total_seconds() // 60)
        if diff_minutes > grace:
            billable_hours = Decimal(str(math.ceil((diff_minutes - grace) / 60)))
            session.late_minutes = diff_minutes
            session.overtime_fee = (billable_hours * overtime_hourly).quantize(Decimal("0.01"))

    session.status = "COMPLETED"
    session.save()

    session.reservation.status = "COMPLETED"
    session.reservation.save(update_fields=["status", "updated_at"])

    session.slot.status = "AVAILABLE"
    session.slot.save(update_fields=["status", "updated_at"])
    return session
