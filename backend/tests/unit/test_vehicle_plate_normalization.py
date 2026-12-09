import pytest

from apps.vehicles.models import Vehicle


@pytest.mark.unit
def test_vehicle_save_uppercases_and_strips_plate(make_user):
    u = make_user("vp@smartparking.city", role="CUSTOMER")
    v = Vehicle.objects.create(
        owner=u, license_plate="  ka01zz0001 ", vehicle_type="SEDAN", make="Hyundai", model_name="Ioniq"
    )
    assert v.license_plate == "KA01ZZ0001"
