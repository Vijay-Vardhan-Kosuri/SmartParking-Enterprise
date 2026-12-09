import pytest
from django.urls import reverse


@pytest.mark.security
def test_operator_blocked_from_facility_creation_and_analytics_export(auth_client):
    client, _ = auth_client("op_blk@smartparking.city", role="PARKING_OPERATOR")
    assert (
        client.post(
            reverse("facilities-list"), {"name": "X", "code": "X", "address": "X", "city": "X"}, format="json"
        ).status_code
        == 403
    )
    assert client.get(reverse("analytics-export-csv")).status_code == 403
