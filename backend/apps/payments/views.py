from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import send_notification
from apps.payments.models import Payment, Refund
from apps.payments.serializers import PaymentSerializer, RefundSerializer
from apps.payments.services import (
    generate_invoice_pdf,
    process_refund_atomic,
    process_sandbox_payment,
)
from apps.rbac.permissions import HasPermission
from apps.reservations.models import Reservation


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Payment.objects.select_related("reservation", "user").all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission_map = {
        "list": "payments.view",
        "retrieve": "payments.view",
        "pay": "payments.pay",
        "refund": "payments.refund",
        "reconcile": "payments.reconcile",
        "invoice": "payments.view",
    }
    filterset_fields = ["status", "payment_method", "is_reconciled"]
    search_fields = ["transaction_reference", "reservation__booking_reference", "user__email"]

    def get_queryset(self):
        user = self.request.user
        if user.primary_role in ("SUPER_ADMIN", "FINANCE_MANAGER"):
            return super().get_queryset()
        return super().get_queryset().filter(user=user)

    @action(detail=False, methods=["post"])
    def pay(self, request):
        reservation_id = request.data.get("reservation")
        payment_method = request.data.get("payment_method", "SANDBOX_CARD")
        card_last4 = request.data.get("card_last4", "4242")
        simulate_failure = bool(request.data.get("simulate_failure", False))
        try:
            payment = process_sandbox_payment(
                reservation_id=reservation_id,
                user=request.user,
                payment_method=payment_method,
                card_last4=card_last4,
                simulate_failure=simulate_failure,
            )
        except Reservation.DoesNotExist:
            return Response({"detail": "Reservation not found."}, status=status.HTTP_404_NOT_FOUND)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=payment.user,
            title="Payment " + ("Confirmed" if payment.status == "SUCCEEDED" else "Failed"),
            message=f"Payment {payment.transaction_reference} status: {payment.status}.",
            category="PAYMENT",
        )
        log_audit_event(
            actor=request.user,
            action="PAYMENT_PROCESSED",
            resource_type="Payment",
            resource_id=str(payment.id),
            details={"status": payment.status, "amount": str(payment.amount)},
            request=request,
        )
        http_status = status.HTTP_201_CREATED if payment.status == "SUCCEEDED" else status.HTTP_402_PAYMENT_REQUIRED
        return Response(PaymentSerializer(payment).data, status=http_status)

    @action(detail=True, methods=["post"])
    def refund(self, request, pk=None):
        payment = self.get_object()
        amount = Decimal(str(request.data.get("amount", payment.amount)))
        reason = request.data.get("reason", "Authorized refund")
        try:
            refund_obj = process_refund_atomic(payment_id=payment.id, amount=amount, reason=reason, actor=request.user)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        send_notification(
            user=payment.user,
            title="Refund Processed",
            message=f"Refund {refund_obj.refund_reference} of {refund_obj.amount} {payment.currency} processed.",
            category="REFUND",
        )
        log_audit_event(
            actor=request.user,
            action="REFUND_PROCESSED",
            resource_type="Refund",
            resource_id=str(refund_obj.id),
            details={"amount": str(amount), "reason": reason},
            request=request,
        )
        return Response(RefundSerializer(refund_obj).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def reconcile(self, request, pk=None):
        payment = self.get_object()
        payment.is_reconciled = True
        payment.reconciled_at = timezone.now()
        payment.save(update_fields=["is_reconciled", "reconciled_at", "updated_at"])
        return Response(PaymentSerializer(payment).data)

    @action(detail=True, methods=["get"])
    def invoice(self, request, pk=None):
        payment = self.get_object()
        pdf_bytes = generate_invoice_pdf(payment)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="invoice-{payment.transaction_reference}.pdf"'
        return response


class RefundViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Refund.objects.select_related("payment").all()
    serializer_class = RefundSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "payments.view"

    def get_queryset(self):
        user = self.request.user
        if user.primary_role in ("SUPER_ADMIN", "FINANCE_MANAGER"):
            return super().get_queryset()
        return super().get_queryset().filter(payment__user=user)
