from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    sale_id = serializers.IntegerField(source="sale.id", read_only=True)

    class Meta:
        model  = Payment
        fields = [
            "id", "sale_id", "method", "amount_paid",
            "change_given", "reference", "created_at",
        ]
        read_only_fields = ["id", "created_at"]
