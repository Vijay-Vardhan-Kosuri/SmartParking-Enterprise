import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.facilities.models import ParkingFacility
from apps.parking.models import ParkingRate, ParkingSlot, ParkingZone
from apps.rbac.services import assign_role_to_user, ensure_default_rbac

User = get_user_model()


@pytest.fixture(autouse=True)
def seed_rbac(db):
    ensure_default_rbac()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_user(db):
    def _make(email: str, role: str = "CUSTOMER", password: str = "StrongPass123!", **kwargs):
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=kwargs.pop("full_name", email.split("@")[0].title()),
            primary_role=role,
            is_active=True,
            is_verified=True,
            **kwargs,
        )
        assign_role_to_user(user, role)
        return user

    return _make


@pytest.fixture
def auth_client(make_user):
    def _client(email: str = "customer@smartparking.city", role: str = "CUSTOMER"):
        user = make_user(email=email, role=role)
        client = APIClient()
        client.force_authenticate(user=user)
        return client, user

    return _client


@pytest.fixture
def sample_facility(db, make_user):
    admin = make_user("facadmin@smartparking.city", role="SUPER_ADMIN")
    facility = ParkingFacility.objects.create(
        name="Central Metro Hub",
        code="CMH-01",
        address="100 Smart City Blvd",
        city="Bengaluru",
        total_capacity=100,
        created_by=admin,
    )
    zone = ParkingZone.objects.create(facility=facility, name="Level 1", code="L1", floor_level=1)
    slot = ParkingSlot.objects.create(facility=facility, zone=zone, slot_code="L1-001", slot_type="STANDARD")
    ParkingRate.objects.create(
        facility=facility,
        slot_type="STANDARD",
        hourly_rate="5.00",
        daily_max_rate="35.00",
        overtime_hourly_rate="10.00",
        grace_period_minutes=15,
    )
    return facility, zone, slot
