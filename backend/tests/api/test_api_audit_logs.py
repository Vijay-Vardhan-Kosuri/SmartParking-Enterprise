import pytest
from django.urls import reverse


@pytest.mark.api
def test_super_admin_can_view_audit_logs(auth_client):
    client, _ = auth_client("aud_sa@smartparking.city", role="SUPER_ADMIN")
    resp = client.get(reverse("audit-logs-list"))
    assert resp.status_code == 200
