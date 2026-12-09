from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.reviews.views import ReviewViewSet

router = DefaultRouter()
router.register("", ReviewViewSet, basename="reviews")

urlpatterns = [path("", include(router.urls))]
