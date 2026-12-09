from rest_framework import serializers

from apps.support.models import SupportTicket


class SupportTicketSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            "id",
            "ticket_number",
            "user",
            "user_email",
            "facility",
            "facility_name",
            "category",
            "priority",
            "status",
            "subject",
            "description",
            "admin_response",
            "resolved_at",
            "created_at",
        ]
        read_only_fields = ["id", "ticket_number", "user", "admin_response", "resolved_at", "created_at"]
