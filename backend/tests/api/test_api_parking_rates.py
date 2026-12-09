import pytest
from django.urls import reverse


@pytest.mark.api
def test_parking_admin_can_create_and_list_rates(auth_client, sample_facility):
    facility, _, _ = sample_facility
    client, _ = auth_client("pa_rate@smartparking.city", role="PARKING_ADMIN")
    resp = client.post(
        reverse("parking-rates-list"),
        {
            "facility": str(facility.id),
            "slot_type": "EV",
            "hourly_rate": "9.50",
            "overtime_hourly_rate": "15.00",
            "grace_period_minutes": 10,
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["slot_type"] == "EV"
