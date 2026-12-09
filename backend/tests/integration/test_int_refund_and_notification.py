from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.notifications.models import Notification


@pytest.mark.integration
def test_refund_triggers_customer_notification(auth_client, sample_facility):
    _, _, slot = sample_facility
    cust, cust_user = auth_client("iref_c@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=1)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    res = cust.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    pay = cust.post(reverse("payments-pay"), {"reservation": res.data["id"]}, format="json")

    fin, _ = auth_client("iref_f@smartparking.city", role="FINANCE_MANAGER")
    ref = fin.post(
        reverse("payments-refund", args=[pay.data["id"]]),
        {"amount": pay.data["amount"], "reason": "Facility closed"},
        format="json",
    )
    assert ref.status_code == 201
    assert Notification.objects.filter(user=cust_user, category="REFUND").exists()
