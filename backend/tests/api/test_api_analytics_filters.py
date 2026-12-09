import pytest
from django.urls import reverse


@pytest.mark.api
def test_parking_admin_can_view_facility_analytics(auth_client, sample_facility):
    client, _ = auth_client("pa_an@smartparking.city", role="PARKING_ADMIN")
    resp = client.get(reverse("analytics-overview"))
    assert resp.status_code == 200
    assert "facility_performance" in resp.data
