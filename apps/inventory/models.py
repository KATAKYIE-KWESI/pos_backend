from django.db import models
from apps.products.models import Product
from apps.auth_users.models import User


class Supplier(models.Model):
    name    = models.CharField(max_length=255)
    phone   = models.CharField(max_length=30, blank=True)
    email   = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    class Meta:
        db_table = "suppliers"

    def __str__(self):
        return self.name


class Inventory(models.Model):
    product             = models.OneToOneField(
        Product, on_delete=models.CASCADE, related_name="inventory"
    )
    quantity            = models.IntegerField(default=0)
    low_stock_threshold = models.IntegerField(default=10)
    supplier            = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table  = "inventory"
        verbose_name_plural = "inventories"
        ordering = ['-id']

    def __str__(self):
        return f"{self.product.name} — {self.quantity} units"

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold


class InventoryLog(models.Model):
    REASON_CHOICES = [
        ("sale",       "Sale"),
        ("restock",    "Restock"),
        ("adjustment", "Adjustment"),
        ("return",     "Return"),
    ]
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="logs")
    change_qty = models.IntegerField()          # positive = in, negative = out
    reason     = models.CharField(max_length=20, choices=REASON_CHOICES)
    note       = models.CharField(max_length=255, blank=True)
    user       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "inventory_logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product.name}: {self.change_qty:+d} ({self.reason})"
