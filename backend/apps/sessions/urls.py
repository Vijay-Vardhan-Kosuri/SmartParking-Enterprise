from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.sessions.views import ParkingSessionViewSet, QRVerificationViewSet

router = DefaultRouter()
router.register("records", ParkingSessionViewSet, basename="parking-sessions")
router.register("qr-logs", QRVerificationViewSet, basename="qr-logs")

urlpatterns = [path("", include(router.urls))]
