import pytest
from django.urls import reverse


@pytest.mark.api
def test_assign_operator_to_facility(auth_client, make_user, sample_facility):
    facility, _, _ = sample_facility
    op = make_user("op_assign@smartparking.city", role="PARKING_OPERATOR")
    client, _ = auth_client("sa_staff@smartparking.city", role="SUPER_ADMIN")
    resp = client.post(
        reverse("facility-staff-list"),
        {
            "facility": str(facility.id),
            "user": str(op.id),
            "staff_role": "PARKING_OPERATOR",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["staff_role"] == "PARKING_OPERATOR"
