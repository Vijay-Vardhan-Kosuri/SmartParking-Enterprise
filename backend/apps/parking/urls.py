from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.parking.views import (
    MaintenanceRecordViewSet,
    ParkingRateViewSet,
    ParkingSlotViewSet,
    ParkingZoneViewSet,
)

router = DefaultRouter()
router.register("zones", ParkingZoneViewSet, basename="parking-zones")
router.register("slots", ParkingSlotViewSet, basename="parking-slots")
router.register("rates", ParkingRateViewSet, basename="parking-rates")
router.register("maintenance", MaintenanceRecordViewSet, basename="parking-maintenance")

urlpatterns = [path("", include(router.urls))]
