import pytest
from django.urls import reverse


@pytest.mark.api
def test_operator_can_update_slot_status(auth_client, sample_facility):
    _, _, slot = sample_facility
    client, _ = auth_client("op_upd@smartparking.city", role="PARKING_OPERATOR")
    resp = client.post(reverse("parking-slots-update-status", args=[slot.id]), {"status": "MAINTENANCE"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "MAINTENANCE"
