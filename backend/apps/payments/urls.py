from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.payments.views import PaymentViewSet, RefundViewSet

router = DefaultRouter()
router.register("transactions", PaymentViewSet, basename="payments")
router.register("refunds", RefundViewSet, basename="refunds")

urlpatterns = [path("", include(router.urls))]
