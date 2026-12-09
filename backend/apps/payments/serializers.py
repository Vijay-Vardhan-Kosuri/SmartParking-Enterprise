from rest_framework import serializers

from apps.payments.models import Payment, Refund


class PaymentSerializer(serializers.ModelSerializer):
    booking_reference = serializers.CharField(source="reservation.booking_reference", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "transaction_reference",
            "reservation",
            "booking_reference",
            "user",
            "user_email",
            "amount",
            "currency",
            "payment_method",
            "status",
            "provider",
            "provider_transaction_id",
            "card_last4",
            "failure_reason",
            "paid_at",
            "is_reconciled",
            "reconciled_at",
            "created_at",
        ]


class RefundSerializer(serializers.ModelSerializer):
    transaction_reference = serializers.CharField(source="payment.transaction_reference", read_only=True)

    class Meta:
        model = Refund
        fields = [
            "id",
            "refund_reference",
            "payment",
            "transaction_reference",
            "amount",
            "reason",
            "status",
            "processed_at",
            "created_at",
        ]
