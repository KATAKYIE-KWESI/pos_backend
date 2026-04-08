from django.db import models
from apps.sales.models import Sale


class Payment(models.Model):
    METHOD_CHOICES = [
        ("cash",         "Cash"),
        ("mobile_money", "Mobile Money"),
        ("card",         "Card"),
    ]
    sale         = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="payments")
    method       = models.CharField(max_length=20, choices=METHOD_CHOICES)
    amount_paid  = models.DecimalField(max_digits=12, decimal_places=2)
    change_given = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reference    = models.CharField(max_length=100, blank=True)   # mobile/card txn ref
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Payment #{self.id} — {self.method} — GHS {self.amount_paid}"
