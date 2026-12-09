import pytest
from django.urls import reverse


@pytest.mark.api
def test_health_endpoint_returns_healthy(api_client):
    resp = api_client.get(reverse("health-check"))
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
