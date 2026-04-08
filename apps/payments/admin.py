from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display  = ["id", "sale", "method", "amount_paid", "change_given", "created_at"]
    list_filter   = ["method"]
    search_fields = ["sale__id", "reference"]
