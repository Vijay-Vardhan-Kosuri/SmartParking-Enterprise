import pytest
from django.core.exceptions import ValidationError

from apps.parking.services import get_facility_slot_summary, transition_slot_status


@pytest.mark.unit
def test_slot_status_transition_state_machine(sample_facility):
    facility, _, slot = sample_facility
    assert slot.status == "AVAILABLE"
    transition_slot_status(slot, "RESERVED")
    assert slot.status == "RESERVED"
    transition_slot_status(slot, "OCCUPIED")
    assert slot.status == "OCCUPIED"
    with pytest.raises(ValidationError):
        transition_slot_status(slot, "RESERVED")

    summary = get_facility_slot_summary(facility.id)
    assert summary["total"] == 1
    assert summary["occupied"] == 1
