import pytest
from django.urls import reverse


@pytest.mark.api
def test_customer_can_register_and_list_vehicles(auth_client):
    client, _ = auth_client("veh@smartparking.city", role="CUSTOMER")
    resp = client.post(
        reverse("vehicles-list"),
        {
            "license_plate": "ka05mn1234",
            "vehicle_type": "EV",
            "make": "Tata",
            "model_name": "Nexon EV",
            "is_ev": True,
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["license_plate"] == "KA05MN1234"
