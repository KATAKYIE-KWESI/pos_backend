from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ["username", "email", "role", "is_active", "date_joined"]
    list_filter   = ["role", "is_active"]
    search_fields = ["username", "email"]
    fieldsets     = BaseUserAdmin.fieldsets + (
        ("POS Role", {"fields": ("role", "phone")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("POS Role", {"fields": ("role", "phone")}),
    )
