from rest_framework import serializers

from apps.reservations.models import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(source="facility.name", read_only=True)
    slot_code = serializers.CharField(source="slot.slot_code", read_only=True)
    slot_type = serializers.CharField(source="slot.slot_type", read_only=True)
    vehicle_plate = serializers.CharField(source="vehicle.license_plate", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "booking_reference",
            "user",
            "user_email",
            "facility",
            "facility_name",
            "slot",
            "slot_code",
            "slot_type",
            "vehicle",
            "vehicle_plate",
            "start_time",
            "end_time",
            "status",
            "total_amount",
            "currency",
            "qr_token",
            "cancellation_reason",
            "cancelled_at",
            "expires_at",
            "notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "booking_reference",
            "user",
            "facility",
            "status",
            "total_amount",
            "qr_token",
            "cancelled_at",
            "expires_at",
            "created_at",
        ]


class ReservationCreateSerializer(serializers.Serializer):
    slot = serializers.UUIDField()
    vehicle = serializers.UUIDField(required=False, allow_null=True)
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    notes = serializers.CharField(required=False, allow_blank=True, default="")
