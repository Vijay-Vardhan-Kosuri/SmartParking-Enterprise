import pytest
from django.urls import reverse


@pytest.mark.api
def test_super_admin_can_list_roles_and_permissions(auth_client):
    client, _ = auth_client("rbac_sa@smartparking.city", role="SUPER_ADMIN")
    roles = client.get(reverse("rbac-roles-list"))
    perms = client.get(reverse("rbac-permissions-list"))
    assert roles.status_code == 200
    assert roles.data["count"] == 6
    assert perms.status_code == 200
    assert perms.data["count"] >= 20
