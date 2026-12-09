from django.core.exceptions import ValidationError

from apps.parking.models import ParkingSlot

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "AVAILABLE": {"RESERVED", "OCCUPIED", "MAINTENANCE", "DAMAGED"},
    "RESERVED": {"OCCUPIED", "AVAILABLE", "MAINTENANCE", "DAMAGED"},
    "OCCUPIED": {"AVAILABLE", "MAINTENANCE", "DAMAGED"},
    "MAINTENANCE": {"AVAILABLE", "DAMAGED"},
    "DAMAGED": {"MAINTENANCE", "AVAILABLE"},
}


def transition_slot_status(slot: ParkingSlot, target_status: str) -> ParkingSlot:
    """Validate and apply a slot status transition."""
    allowed = ALLOWED_TRANSITIONS.get(slot.status, set())
    if target_status not in allowed and target_status != slot.status:
        raise ValidationError(f"Cannot transition slot {slot.slot_code} from {slot.status} to {target_status}.")
    slot.status = target_status
    slot.save(update_fields=["status", "updated_at"])
    return slot


def get_facility_slot_summary(facility_id) -> dict[str, int]:
    """Summarize slot counts by status for a facility."""
    qs = ParkingSlot.objects.filter(facility_id=facility_id, is_active=True)
    return {
        "total": qs.count(),
        "available": qs.filter(status="AVAILABLE").count(),
        "reserved": qs.filter(status="RESERVED").count(),
        "occupied": qs.filter(status="OCCUPIED").count(),
        "maintenance": qs.filter(status__in=("MAINTENANCE", "DAMAGED")).count(),
    }
