import pytest
from django.urls import reverse


@pytest.mark.api
def test_bulk_generate_ev_slots(auth_client, sample_facility):
    facility, zone, _ = sample_facility
    client, _ = auth_client("sa_bulk@smartparking.city", role="SUPER_ADMIN")
    resp = client.post(
        reverse("parking-slots-bulk-generate"),
        {
            "facility": str(facility.id),
            "zone": str(zone.id),
            "prefix": "EV",
            "count": 5,
            "slot_type": "EV",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["created_count"] == 5
    assert all(s["has_ev_charger"] is True for s in resp.data["slots"])
