from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.reservations.views import ReservationViewSet

router = DefaultRouter()
router.register("", ReservationViewSet, basename="reservations")

urlpatterns = [path("", include(router.urls))]
