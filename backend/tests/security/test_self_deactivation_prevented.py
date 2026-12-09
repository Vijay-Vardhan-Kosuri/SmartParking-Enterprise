import pytest
from django.urls import reverse


@pytest.mark.security
def test_super_admin_cannot_deactivate_self(auth_client):
    client, user = auth_client("self_sa@smartparking.city", role="SUPER_ADMIN")
    resp = client.post(reverse("admin-users-deactivate", args=[user.id]))
    assert resp.status_code == 400
