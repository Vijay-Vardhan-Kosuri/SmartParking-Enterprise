import pytest
from django.urls import reverse


@pytest.mark.rbac
@pytest.mark.security
@pytest.mark.parametrize(
    "role,expected_status",
    [
        ("SUPER_ADMIN", 200),
        ("PARKING_ADMIN", 403),
        ("PARKING_OPERATOR", 403),
        ("CUSTOMER", 403),
        ("SECURITY_OFFICER", 403),
        ("FINANCE_MANAGER", 403),
    ],
)
def test_user_management_list_requires_users_view_permission(auth_client, role, expected_status):
    client, _ = auth_client(email=f"{role.lower()}@smartparking.city", role=role)
    response = client.get(reverse("admin-users-list"))
    assert response.status_code == expected_status


@pytest.mark.rbac
@pytest.mark.security
def test_customer_cannot_create_parking_facility(auth_client):
    client, _ = auth_client(email="cust1@smartparking.city", role="CUSTOMER")
    response = client.post(
        reverse("facilities-list"),
        {
            "name": "Unauthorized Hub",
            "code": "UNAUTH-1",
            "address": "123 Fake St",
            "city": "Delhi",
            "total_capacity": 20,
        },
        format="json",
    )
    assert response.status_code == 403


@pytest.mark.rbac
@pytest.mark.security
def test_security_officer_cannot_issue_refund(auth_client):
    client, _ = auth_client(email="sec@smartparking.city", role="SECURITY_OFFICER")
    response = client.get(reverse("payments-list"))
    assert response.status_code == 403
