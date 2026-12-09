import pytest
from django.urls import reverse


@pytest.mark.api
def test_super_admin_can_create_and_list_facilities(auth_client):
    client, _ = auth_client("sa_fac@smartparking.city", role="SUPER_ADMIN")
    create = client.post(
        reverse("facilities-list"),
        {
            "name": "Tech Park Hub",
            "code": "TPH-01",
            "address": "Outer Ring Road",
            "city": "Bengaluru",
            "total_capacity": 200,
        },
        format="json",
    )
    assert create.status_code == 201
    listing = client.get(reverse("facilities-list"))
    assert listing.status_code == 200
    assert listing.data["count"] >= 1
