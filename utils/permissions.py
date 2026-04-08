from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admins."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role == "admin"
        )


class IsManager(BasePermission):
    """Admins and managers."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role in ("admin", "manager")
        )


class IsCashier(BasePermission):
    """Any authenticated staff (admin, manager, cashier)."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role in ("admin", "manager", "cashier")
        )
