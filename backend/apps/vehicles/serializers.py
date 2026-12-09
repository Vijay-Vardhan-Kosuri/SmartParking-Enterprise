from rest_framework import serializers

from apps.vehicles.models import Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            "id",
            "owner",
            "owner_email",
            "license_plate",
            "vehicle_type",
            "make",
            "model_name",
            "color",
            "is_ev",
            "is_verified",
            "is_default",
            "created_at",
        ]
        read_only_fields = ["id", "owner", "is_verified", "created_at"]
