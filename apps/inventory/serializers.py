from rest_framework import serializers
from .models import Supplier, Inventory, InventoryLog


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Supplier
        fields = ["id", "name", "phone", "email", "address"]
        read_only_fields = ["id"]


class InventorySerializer(serializers.ModelSerializer):
    product_name  = serializers.CharField(source="product.name",    read_only=True)
    product_barcode = serializers.CharField(source="product.barcode", read_only=True)
    is_low_stock  = serializers.BooleanField(read_only=True)

    class Meta:
        model  = Inventory
        fields = [
            "id", "product", "product_name", "product_barcode",
            "quantity", "low_stock_threshold", "is_low_stock",
            "supplier", "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]


class InventoryLogSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    username     = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model  = InventoryLog
        fields = [
            "id", "product", "product_name", "change_qty",
            "reason", "note", "user", "username", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class StockAdjustSerializer(serializers.Serializer):
    product_id  = serializers.IntegerField()
    change_qty  = serializers.IntegerField()
    reason      = serializers.ChoiceField(choices=["restock", "adjustment", "return"])
    note        = serializers.CharField(max_length=255, required=False, allow_blank=True)
