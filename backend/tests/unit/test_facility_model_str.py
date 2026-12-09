import pytest


@pytest.mark.unit
def test_facility_zone_slot_str(sample_facility):
    fac, zone, slot = sample_facility
    assert "CMH-01" in str(fac)
    assert "L1" in str(zone)
    assert "L1-001" in str(slot)
