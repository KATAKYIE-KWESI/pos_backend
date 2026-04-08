from django.contrib import admin
from .models import Supplier, Inventory, InventoryLog


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display  = ["name", "phone", "email"]
    search_fields = ["name", "email"]


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display  = ["product", "quantity", "low_stock_threshold", "updated_at"]
    list_filter   = ["supplier"]
    search_fields = ["product__name"]


@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display  = ["product", "change_qty", "reason", "user", "created_at"]
    list_filter   = ["reason"]
    search_fields = ["product__name"]
