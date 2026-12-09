from rest_framework import serializers

from apps.parking.models import MaintenanceRecord, ParkingRate, ParkingSlot, ParkingZone


class ParkingZoneSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(source="facility.name", read_only=True)
    slot_count = serializers.SerializerMethodField()

    class Meta:
        model = ParkingZone
        fields = [
            "id",
            "facility",
            "facility_name",
            "name",
            "code",
            "floor_level",
            "description",
            "is_active",
            "slot_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_slot_count(self, obj: ParkingZone) -> int:
        return obj.slots.filter(is_active=True).count()


class ParkingSlotSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = ParkingSlot
        fields = [
            "id",
            "facility",
            "facility_name",
            "zone",
            "zone_name",
            "slot_code",
            "slot_type",
            "status",
            "has_ev_charger",
            "is_covered",
            "is_active",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ParkingRateSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = ParkingRate
        fields = [
            "id",
            "facility",
            "facility_name",
            "slot_type",
            "hourly_rate",
            "daily_max_rate",
            "overtime_hourly_rate",
            "grace_period_minutes",
            "currency",
            "is_active",
        ]


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    slot_code = serializers.CharField(source="slot.slot_code", read_only=True)
    reported_by_email = serializers.EmailField(source="reported_by.email", read_only=True)

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id",
            "slot",
            "slot_code",
            "reported_by",
            "reported_by_email",
            "issue_title",
            "description",
            "severity",
            "status",
            "resolved_at",
            "created_at",
        ]
        read_only_fields = ["id", "reported_by", "created_at"]
