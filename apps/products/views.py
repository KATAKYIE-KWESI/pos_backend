from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from utils.permissions import IsAdmin, IsManager
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer, ProductListSerializer
from .filters import ProductFilter


class CategoryViewSet(viewsets.ModelViewSet):
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [IsAuthenticated, IsManager]
    search_fields      = ["name"]
    ordering_fields    = ["name", "created_at"]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category", "inventory").filter(is_active=True)
    permission_classes = [IsAuthenticated]
    filterset_class    = ProductFilter
    search_fields      = ["name", "barcode", "description"]
    ordering_fields    = ["name", "price", "created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return ProductListSerializer
        return ProductSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsManager()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = Product.objects.select_related("category", "inventory")
        # Admins/managers can see inactive products
        if self.request.user.role not in ("admin", "manager"):
            qs = qs.filter(is_active=True)
        return qs

    @action(detail=False, methods=["get"], url_path="by-barcode")
    def by_barcode(self, request):
        barcode = request.query_params.get("code")
        if not barcode:
            return Response({"detail": "Provide ?code=<barcode>"}, status=400)
        try:
            product = self.get_queryset().get(barcode=barcode)
            return Response(ProductListSerializer(product).data)
        except Product.DoesNotExist:
            return Response({"detail": "Product not found."}, status=404)
