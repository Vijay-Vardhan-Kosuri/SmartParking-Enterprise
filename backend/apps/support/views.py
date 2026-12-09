from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.rbac.permissions import HasPermission
from apps.support.models import SupportTicket
from apps.support.serializers import SupportTicketSerializer


class SupportTicketViewSet(viewsets.ModelViewSet):
    queryset = SupportTicket.objects.select_related("user", "facility").all()
    serializer_class = SupportTicketSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "support.view",
        "retrieve": "support.view",
        "create": "support.create",
        "respond": "support.respond",
    }
    filterset_fields = ["category", "priority", "status"]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role in ("SUPER_ADMIN", "PARKING_ADMIN"):
            return super().get_queryset()
        return super().get_queryset().filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def respond(self, request, pk=None):
        ticket = self.get_object()
        ticket.admin_response = request.data.get("admin_response", "")
        ticket.status = request.data.get("status", "RESOLVED")
        ticket.responded_by = request.user
        if ticket.status in ("RESOLVED", "CLOSED"):
            ticket.resolved_at = timezone.now()
        ticket.save()
        return Response(SupportTicketSerializer(ticket).data)
