from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction, models  # Added models for low-stock filter
from utils.permissions import IsManager
from .models import Supplier, Inventory, InventoryLog
from .serializers import (
    SupplierSerializer, InventorySerializer,
    InventoryLogSerializer, StockAdjustSerializer,
)

class SupplierViewSet(viewsets.ModelViewSet):
    queryset           = Supplier.objects.all()
    serializer_class   = SupplierSerializer
    permission_classes = [IsAuthenticated, IsManager]
    search_fields      = ["name", "email"]

class InventoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Inventory.objects.select_related("product", "supplier").all()
    serializer_class   = InventorySerializer
    permission_classes = [IsAuthenticated, IsManager]
    search_fields      = ["product__name", "product__barcode"]
    ordering_fields    = ["quantity", "updated_at"]

    @action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        # Optimized filter: find items where quantity is less than or equal to threshold
        items = self.get_queryset().filter(quantity__lte=models.F('low_stock_threshold'))
        serializer = self.get_serializer(items, many=True)
        return Response(serializer.data)

    # FIXED: Now correctly indented inside the ViewSet
    @action(detail=False, methods=["post"], url_path="adjust")
    def adjust(self, request):
        serializer = StockAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                # Lock the row to prevent race conditions during heavy sales/updates
                inventory = Inventory.objects.select_for_update().get(product_id=data["product_id"])

                new_qty = inventory.quantity + data["change_qty"]
                if new_qty < 0:
                    return Response(
                        {"detail": "Adjustment would result in negative stock."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                inventory.quantity = new_qty
                inventory.save()

                # Record the movement in the logs
                InventoryLog.objects.create(
                    product_id=data["product_id"],
                    change_qty=data["change_qty"],
                    reason=data["reason"],
                    note=data.get("note", ""),
                    user=request.user,
                )

            return Response(InventorySerializer(inventory).data)

        except Inventory.DoesNotExist:
            return Response({"detail": "Inventory record not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InventoryLogListView(generics.ListAPIView):
    queryset           = InventoryLog.objects.select_related("product", "user").all()
    serializer_class   = InventoryLogSerializer
    permission_classes = [IsAuthenticated, IsManager]
    filterset_fields   = ["product", "reason"]
    ordering_fields    = ["created_at"]