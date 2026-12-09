import pytest
from django.urls import reverse


@pytest.mark.api
def test_authenticated_user_can_get_and_update_profile(auth_client):
    client, _ = auth_client("prof@smartparking.city", role="CUSTOMER")
    resp = client.get(reverse("auth-profile"))
    assert resp.status_code == 200
    assert resp.data["email"] == "prof@smartparking.city"
    upd = client.patch(reverse("auth-profile"), {"full_name": "Updated Driver"}, format="json")
    assert upd.status_code == 200
    assert upd.data["full_name"] == "Updated Driver"
