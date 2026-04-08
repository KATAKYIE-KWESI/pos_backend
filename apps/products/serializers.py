from rest_framework import serializers
from apps.products.models import Product, Category
from apps.inventory.models import Inventory

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]

class ProductSerializer(serializers.ModelSerializer):
    """ Used for creating/updating: Handles the Product + Inventory logic """
    stock_quantity = serializers.IntegerField(write_only=True, required=False, default=0)
    low_stock_threshold = serializers.IntegerField(write_only=True, required=False, default=10)
    supplier_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "category", "price", "barcode", "image",
            "description", "is_active", "stock_quantity",
            "low_stock_threshold", "supplier_id"
        ]

    def create(self, validated_data):
        # Extract the inventory-specific data
        qty = validated_data.pop('stock_quantity', 0)
        threshold = validated_data.pop('low_stock_threshold', 10)
        sid = validated_data.pop('supplier_id', None)

        # Create the Product
        product = Product.objects.create(**validated_data)

        # Automatically create the corresponding Inventory record
        Inventory.objects.create(
            product=product,
            quantity=qty,
            low_stock_threshold=threshold,
            supplier_id=sid
        )
        return product

class ProductListSerializer(serializers.ModelSerializer):
    """ Used for the table view: Includes stock and category names """
    category_name = serializers.CharField(source="category.name", read_only=True)
    stock_quantity = serializers.IntegerField(source="inventory.quantity", read_only=True)
    is_low_stock = serializers.BooleanField(source="inventory.is_low_stock", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "category", "category_name", "price",
            "barcode", "image", "is_active", "stock_quantity", "is_low_stock"
        ]