from django.db import models
from apps.auth_users.models import User
from apps.products.models import Product
from apps.customers.models import Customer


class Sale(models.Model):
    STATUS_CHOICES = [
        ("completed", "Completed"),
        ("refunded",  "Refunded"),
        ("voided",    "Voided"),
    ]
    user         = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="sales")
    customer     = models.ForeignKey(
        Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales"
    )
    subtotal     = models.DecimalField(max_digits=12, decimal_places=2)
    discount     = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax          = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")
    note         = models.CharField(max_length=255, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)

    class Meta:
        db_table = "sales"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Sale #{self.id} — GHS {self.total_amount}"


class SaleItem(models.Model):
    sale       = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    product    = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="sale_items")
    quantity   = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "sale_items"

    @property
    def subtotal(self):
        # Check if either field is None before multiplying
        if self.quantity is None or self.unit_price is None:
            return 0
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"
