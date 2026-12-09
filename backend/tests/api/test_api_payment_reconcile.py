from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone


@pytest.mark.api
def test_finance_manager_can_reconcile_payment(auth_client, sample_facility):
    _, _, slot = sample_facility
    cust_client, _ = auth_client("cust_rec@smartparking.city", role="CUSTOMER")
    start = (timezone.now() + timedelta(hours=1)).isoformat()
    end = (timezone.now() + timedelta(hours=2)).isoformat()
    res = cust_client.post(
        reverse("reservations-list"), {"slot": str(slot.id), "start_time": start, "end_time": end}, format="json"
    )
    pay = cust_client.post(reverse("payments-pay"), {"reservation": res.data["id"]}, format="json")

    fin_client, _ = auth_client("fin_rec@smartparking.city", role="FINANCE_MANAGER")
    rec = fin_client.post(reverse("payments-reconcile", args=[pay.data["id"]]))
    assert rec.status_code == 200
    assert rec.data["is_reconciled"] is True
