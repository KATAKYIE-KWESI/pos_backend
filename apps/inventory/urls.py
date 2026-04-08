from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import SupplierViewSet, InventoryViewSet, InventoryLogListView

router = SimpleRouter()
router.register("suppliers", SupplierViewSet, basename="supplier")
router.register("stock",     InventoryViewSet, basename="inventory")

urlpatterns = [
    path("logs/", InventoryLogListView.as_view(), name="inventory-logs"),
] + router.urls