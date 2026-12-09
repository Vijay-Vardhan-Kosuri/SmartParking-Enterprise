import pytest

from apps.audit.services import log_audit_event


@pytest.mark.unit
def test_log_audit_event_persists_record(make_user):
    u = make_user("aud_u@smartparking.city", role="SUPER_ADMIN")
    entry = log_audit_event(actor=u, action="TEST_EVENT", resource_type="System", resource_id="1", severity="WARNING")
    assert entry.actor_email == "aud_u@smartparking.city"
    assert entry.severity == "WARNING"
