import pytest
from django.urls import reverse


@pytest.mark.api
def test_maintenance_report_and_resolve_restores_slot(auth_client, sample_facility):
    _, _, slot = sample_facility
    op_client, _ = auth_client("op_m@smartparking.city", role="PARKING_OPERATOR")
    rep = op_client.post(
        reverse("parking-maintenance-list"),
        {
            "slot": str(slot.id),
            "issue_title": "Broken barrier sensor",
            "description": "Sensor not detecting vehicle",
            "severity": "HIGH",
        },
        format="json",
    )
    assert rep.status_code == 201
    slot.refresh_from_db()
    assert slot.status == "MAINTENANCE"

    sa_client, _ = auth_client("sa_m@smartparking.city", role="SUPER_ADMIN")
    res = sa_client.post(reverse("parking-maintenance-resolve", args=[rep.data["id"]]))
    assert res.status_code == 200
    assert res.data["status"] == "RESOLVED"
    slot.refresh_from_db()
    assert slot.status == "AVAILABLE"
