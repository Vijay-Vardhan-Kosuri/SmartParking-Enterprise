import pytest
from django.urls import reverse

from apps.vehicles.models import Vehicle


@pytest.mark.security
def test_customer_cannot_view_another_users_vehicle(auth_client, make_user):
    other = make_user("other_v@smartparking.city", role="CUSTOMER")
    v = Vehicle.objects.create(
        owner=other, license_plate="MH12DE1433", vehicle_type="SEDAN", make="Honda", model_name="City"
    )
    client, _ = auth_client("attacker_v@smartparking.city", role="CUSTOMER")
    assert client.get(reverse("vehicles-detail", args=[v.id])).status_code == 404
