import pytest
from django.urls import reverse


@pytest.mark.security
@pytest.mark.rbac
def test_parking_admin_cannot_access_audit_logs_or_rbac_admin(auth_client):
    client, _ = auth_client("neg_parking_admin@smartparking.city", role="PARKING_ADMIN")
    assert client.get(reverse("audit-logs-list")).status_code == 403
    assert client.get(reverse("rbac-roles-list")).status_code == 403
    assert client.get(reverse("admin-users-list")).status_code == 403
