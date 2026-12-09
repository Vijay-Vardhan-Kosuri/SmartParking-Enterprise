import pytest

from apps.notifications.services import send_notification


@pytest.mark.unit
def test_send_notification_defaults_unread(make_user):
    u = make_user("ns@smartparking.city", role="CUSTOMER")
    n = send_notification(user=u, title="Alert", message="Test message")
    assert n.is_read is False
    assert n.channel == "IN_APP"
