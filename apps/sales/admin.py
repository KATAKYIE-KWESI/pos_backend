from django.contrib import admin
from .models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model  = SaleItem
    extra  = 0
    readonly_fields = ["subtotal"]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display   = ["id", "user", "customer", "total_amount", "status", "created_at"]
    list_filter    = ["status"]
    search_fields  = ["id", "user__username"]
    inlines        = [SaleItemInline]
    readonly_fields = ["subtotal", "tax", "total_amount"]
