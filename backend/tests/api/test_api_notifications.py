import pytest
from django.urls import reverse

from apps.notifications.services import send_notification


@pytest.mark.api
def test_notifications_list_and_mark_all_read(auth_client):
    client, user = auth_client("notif_api@smartparking.city", role="CUSTOMER")
    send_notification(user=user, title="Welcome", message="Account active", category="BOOKING")
    resp = client.get(reverse("notifications-list"))
    assert resp.status_code == 200
    assert resp.data["count"] == 1
    mark = client.post(reverse("notifications-mark-all-read"))
    assert mark.status_code == 200
    assert mark.data["marked_read"] == 1
