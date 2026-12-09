import pytest
from django.urls import reverse


@pytest.mark.api
def test_customer_can_submit_facility_review(auth_client, sample_facility):
    facility, _, _ = sample_facility
    client, _ = auth_client("rev@smartparking.city", role="CUSTOMER")
    resp = client.post(
        reverse("reviews-list"),
        {
            "facility": str(facility.id),
            "rating": 5,
            "title": "Clean and fast EV charging",
            "comment": "QR gate opened immediately.",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["rating"] == 5
