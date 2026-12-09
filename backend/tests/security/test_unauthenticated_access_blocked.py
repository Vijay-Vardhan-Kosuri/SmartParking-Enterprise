import pytest
from django.urls import reverse


@pytest.mark.security
@pytest.mark.parametrize(
    "url_name",
    [
        "auth-profile",
        "facilities-list",
        "parking-slots-list",
        "reservations-list",
        "payments-list",
        "analytics-overview",
        "audit-logs-list",
    ],
)
def test_anonymous_requests_receive_401(api_client, url_name):
    assert api_client.get(reverse(url_name)).status_code == 401
