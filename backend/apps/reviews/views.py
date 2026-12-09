from rest_framework import permissions, viewsets

from apps.rbac.permissions import HasPermission
from apps.reviews.models import Review
from apps.reviews.serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related("facility", "user").all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "reviews.view",
        "retrieve": "reviews.view",
        "create": "reviews.create",
        "update": "reviews.create",
        "partial_update": "reviews.create",
        "destroy": "reviews.create",
    }
    filterset_fields = ["facility", "rating"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
