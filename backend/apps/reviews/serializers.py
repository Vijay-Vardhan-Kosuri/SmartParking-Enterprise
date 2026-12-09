from rest_framework import serializers

from apps.reviews.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "facility",
            "facility_name",
            "user",
            "user_name",
            "rating",
            "title",
            "comment",
            "is_verified_stay",
            "created_at",
        ]
        read_only_fields = ["id", "user", "is_verified_stay", "created_at"]
