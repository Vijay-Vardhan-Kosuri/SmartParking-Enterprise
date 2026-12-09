import pytest
from django.urls import reverse


@pytest.mark.api
def test_create_and_filter_parking_zones(auth_client, sample_facility):
    facility, _, _ = sample_facility
    client, _ = auth_client("pa_zone@smartparking.city", role="PARKING_ADMIN")
    resp = client.post(
        reverse("parking-zones-list"),
        {
            "facility": str(facility.id),
            "name": "Basement 1",
            "code": "B1",
            "floor_level": -1,
        },
        format="json",
    )
    assert resp.status_code == 201
    listed = client.get(reverse("parking-zones-list"), {"facility": str(facility.id)})
    assert listed.status_code == 200
    assert listed.data["count"] >= 2
