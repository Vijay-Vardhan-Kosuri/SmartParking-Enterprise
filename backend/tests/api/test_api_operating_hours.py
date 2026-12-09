import pytest
from django.urls import reverse


@pytest.mark.api
def test_create_operating_hours_for_facility(auth_client, sample_facility):
    facility, _, _ = sample_facility
    client, _ = auth_client("sa_hrs@smartparking.city", role="SUPER_ADMIN")
    resp = client.post(
        reverse("facility-hours-list"),
        {
            "facility": str(facility.id),
            "day_of_week": 0,
            "open_time": "06:00:00",
            "close_time": "23:00:00",
            "is_closed": False,
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["day_name"] == "Monday"
