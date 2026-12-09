from rest_framework import serializers

from apps.facilities.models import FacilityStaff, OperatingHours, ParkingFacility


class OperatingHoursSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model = OperatingHours
        fields = ["id", "facility", "day_of_week", "day_name", "open_time", "close_time", "is_closed"]


class FacilityStaffSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = FacilityStaff
        fields = [
            "id",
            "facility",
            "facility_name",
            "user",
            "user_email",
            "user_name",
            "staff_role",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ParkingFacilitySerializer(serializers.ModelSerializer):
    operating_hours = OperatingHoursSerializer(many=True, read_only=True)
    available_slots_count = serializers.SerializerMethodField()
    total_slots_count = serializers.SerializerMethodField()

    class Meta:
        model = ParkingFacility
        fields = [
            "id",
            "name",
            "code",
            "description",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "latitude",
            "longitude",
            "total_capacity",
            "total_slots_count",
            "available_slots_count",
            "amenities",
            "accessibility_features",
            "image_url",
            "is_active",
            "is_24_hours",
            "contact_phone",
            "contact_email",
            "operating_hours",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_total_slots_count(self, obj: ParkingFacility) -> int:
        return obj.slots.filter(is_active=True).count()

    def get_available_slots_count(self, obj: ParkingFacility) -> int:
        return obj.slots.filter(is_active=True, status="AVAILABLE").count()
