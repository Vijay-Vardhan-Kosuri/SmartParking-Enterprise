from rest_framework import serializers

from apps.sessions.models import ParkingSession, QRVerification


class ParkingSessionSerializer(serializers.ModelSerializer):
    booking_reference = serializers.CharField(source="reservation.booking_reference", read_only=True)
    slot_code = serializers.CharField(source="slot.slot_code", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = ParkingSession
        fields = [
            "id",
            "reservation",
            "booking_reference",
            "facility",
            "facility_name",
            "slot",
            "slot_code",
            "entry_time",
            "exit_time",
            "vehicle_plate_observed",
            "status",
            "late_minutes",
            "overtime_fee",
            "flagged_reason",
            "created_at",
        ]


class QRVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = QRVerification
        fields = [
            "id",
            "reservation",
            "qr_token_scanned",
            "scan_type",
            "result",
            "notes",
            "created_at",
        ]
