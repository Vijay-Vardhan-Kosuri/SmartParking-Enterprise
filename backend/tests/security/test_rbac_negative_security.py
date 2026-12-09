import pytest
from django.urls import reverse


@pytest.mark.security
@pytest.mark.rbac
def test_security_cannot_access_audit_logs_or_rbac_admin(auth_client):
    client, _ = auth_client("neg_security@smartparking.city", role="SECURITY_OFFICER")
    assert client.get(reverse("audit-logs-list")).status_code == 403
    assert client.get(reverse("rbac-roles-list")).status_code == 403
    assert client.get(reverse("admin-users-list")).status_code == 403
