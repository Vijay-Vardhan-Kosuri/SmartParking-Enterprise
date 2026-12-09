from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.facilities.views import (
    FacilityStaffViewSet,
    OperatingHoursViewSet,
    ParkingFacilityViewSet,
)

router = DefaultRouter()
router.register("locations", ParkingFacilityViewSet, basename="facilities")
router.register("hours", OperatingHoursViewSet, basename="facility-hours")
router.register("staff", FacilityStaffViewSet, basename="facility-staff")

urlpatterns = [path("", include(router.urls))]
