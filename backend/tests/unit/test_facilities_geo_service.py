import pytest

from apps.facilities.models import ParkingFacility
from apps.facilities.services import find_nearby_facilities, haversine_km


@pytest.mark.unit
def test_haversine_and_nearby_facilities(db, make_user):
    admin = make_user("geo@smartparking.city", role="SUPER_ADMIN")
    near = ParkingFacility.objects.create(
        name="MG Road Hub",
        code="MGR-01",
        address="MG Road",
        city="Bengaluru",
        latitude="12.975600",
        longitude="77.606600",
        total_capacity=50,
        created_by=admin,
    )
    far = ParkingFacility.objects.create(
        name="Delhi Hub",
        code="DEL-01",
        address="CP",
        city="New Delhi",
        latitude="28.631500",
        longitude="77.216700",
        total_capacity=100,
        created_by=admin,
    )
    dist = haversine_km(12.9716, 77.5946, 12.9756, 77.6066)
    assert dist < 2.0

    nearby = find_nearby_facilities([near, far], 12.9716, 77.5946, max_km=10.0)
    assert len(nearby) == 1
    assert nearby[0][0].code == "MGR-01"
