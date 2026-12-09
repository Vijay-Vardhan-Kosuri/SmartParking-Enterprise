import pytest
from django.urls import reverse


@pytest.mark.security
def test_finance_manager_cannot_create_or_update_slots(auth_client, sample_facility):
    _, _, slot = sample_facility
    client, _ = auth_client("fin_blk@smartparking.city", role="FINANCE_MANAGER")
    assert (
        client.post(
            reverse("parking-slots-update-status", args=[slot.id]), {"status": "DAMAGED"}, format="json"
        ).status_code
        == 403
    )
