from rest_framework import serializers
from django.db import transaction
from django.db.models import F
from .models import Sale, SaleItem
from apps.products.models import Product
from apps.inventory.models import Inventory, InventoryLog
from apps.customers.models import Customer


class SaleItemReadSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = SaleItem
        fields = ["id", "product", "product_name", "quantity", "unit_price", "subtotal"]


class SaleItemWriteSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class SaleReadSerializer(serializers.ModelSerializer):
    items = SaleItemReadSerializer(many=True, read_only=True)
    cashier = serializers.CharField(source="user.username", read_only=True)
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    payment = serializers.SerializerMethodField()

    class Meta:
        model = Sale
        fields = [
            "id", "cashier", "customer", "customer_name",
            "subtotal", "discount", "tax", "total_amount",
            "status", "is_paid", "note", "items", "payment", "created_at",
        ]

    def get_payment(self, obj):
        p = obj.payments.first()
        if p:
            return {
                "method": p.method,
                "amount_paid": p.amount_paid,
                "change_given": p.change_given
            }
        return None


class CreateSaleSerializer(serializers.Serializer):
    items = SaleItemWriteSerializer(many=True)
    discount = serializers.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_rate = serializers.DecimalField(max_digits=5, decimal_places=2, default=0)
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    note = serializers.CharField(max_length=255, required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(choices=["cash", "mobile_money", "card"])
    amount_paid = serializers.DecimalField(max_digits=12, decimal_places=2)

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Sale must have at least one item.")
        return items

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        items_data = validated_data["items"]
        discount = validated_data.get("discount", 0)
        tax_rate = validated_data.get("tax_rate", 0)
        customer_id = validated_data.get("customer_id")
        note = validated_data.get("note", "")
        method = validated_data["payment_method"]
        amount_paid = validated_data["amount_paid"]

        # 1. Validate stock and collect products
        products = {}
        for item in items_data:
            try:
                product = Product.objects.select_related("inventory").get(
                    pk=item["product_id"], is_active=True
                )
            except Product.DoesNotExist:
                raise serializers.ValidationError(f"Product {item['product_id']} not found.")

            inv = getattr(product, "inventory", None)
            if inv is None or inv.quantity < item["quantity"]:
                raise serializers.ValidationError(f"Insufficient stock for '{product.name}'.")
            products[item["product_id"]] = product

        # 2. Calculate totals
        subtotal = sum(products[i["product_id"]].price * i["quantity"] for i in items_data)
        tax = subtotal * (tax_rate / 100)
        total = subtotal - discount + tax

        # 3. Handle Payment Logic
        # For MoMo, we allow creation even if amount_paid isn't settled yet
        is_paid = False
        status = "pending"

        if method == "cash":
            if amount_paid < total:
                raise serializers.ValidationError(f"Insufficient cash provided. Required: {total:.2f}")
            is_paid = True
            status = "completed"
        elif method == "card":
            # Assuming card is swiped at terminal first
            is_paid = True
            status = "completed"

        # 4. Create the Sale record
        sale = Sale.objects.create(
            user=user,
            customer=Customer.objects.filter(pk=customer_id).first() if customer_id else None,
            subtotal=subtotal,
            discount=discount,
            tax=tax,
            total_amount=total,
            note=note,
            status=status,
            is_paid=is_paid
        )

        # 5. Deduct Inventory and create logs
        for item in items_data:
            product = products[item["product_id"]]
            SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=item["quantity"],
                unit_price=product.price
            )
            Inventory.objects.filter(product=product).update(quantity=F("quantity") - item["quantity"])
            InventoryLog.objects.create(
                product=product, change_qty=-item["quantity"],
                reason="sale", note=f"Sale #{sale.id}", user=user
            )

        # 6. Record Payment
        from apps.payments.models import Payment
        change = amount_paid - total if method == "cash" else 0
        Payment.objects.create(
            sale=sale,
            method=method,
            amount_paid=amount_paid if method == "cash" else total,
            change_given=max(change, 0)
        )

        # 7. Loyalty Points
        if sale.customer:
            sale.customer.loyalty_points = F("loyalty_points") + int(total)
            sale.customer.save(update_fields=["loyalty_points"])

        return sale