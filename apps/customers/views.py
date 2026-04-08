from rest_framework import viewsets, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from utils.permissions import IsManager, IsCashier
from .models import Customer
from .serializers import CustomerSerializer, CustomerListSerializer
from apps.sales.serializers import SaleReadSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset           = Customer.objects.all()
    permission_classes = [IsAuthenticated, IsCashier]
    search_fields      = ["name", "phone", "email"]
    ordering_fields    = ["name", "loyalty_points", "created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return CustomerListSerializer
        return CustomerSerializer

    def get_permissions(self):
        if self.action in ("destroy",):
            return [IsAuthenticated(), IsManager()]
        return [IsAuthenticated(), IsCashier()]

    @action(detail=True, methods=["get"], url_path="history")
    def purchase_history(self, request, pk=None):
        customer = self.get_object()
        sales    = customer.sales.prefetch_related("items__product", "payments").all()
        return Response(SaleReadSerializer(sales, many=True).data)
