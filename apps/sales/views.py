from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http import FileResponse
from utils.permissions import IsManager, IsCashier
from utils.receipt_generator import generate_receipt_pdf
from .models import Sale
from .serializers import CreateSaleSerializer, SaleReadSerializer


class CreateSaleView(APIView):
    permission_classes = [IsAuthenticated, IsCashier]

    def post(self, request):
        serializer = CreateSaleSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        sale = serializer.save()
        return Response(SaleReadSerializer(sale).data, status=status.HTTP_201_CREATED)


class SaleListView(generics.ListAPIView):
    serializer_class = SaleReadSerializer
    permission_classes = [IsAuthenticated]

    filterset_fields = ["status", "user", "customer"]
    search_fields = ["id"]
    ordering_fields = ["created_at", "total_amount"]

    def get_queryset(self):
        qs = Sale.objects.prefetch_related("items__product", "payments").select_related(
            "user", "customer"
        )
        # cashier only sees their own work.
        if hasattr(self.request.user, 'role') and self.request.user.role == "cashier":
            qs = qs.filter(user=self.request.user)
        return qs

class SaleDetailView(generics.RetrieveAPIView):
    queryset           = Sale.objects.prefetch_related("items__product", "payments")
    serializer_class   = SaleReadSerializer
    permission_classes = [IsAuthenticated]


class ReceiptPDFView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            sale = Sale.objects.prefetch_related("items__product", "payments").select_related(
                "user", "customer"
            ).get(pk=pk)
        except Sale.DoesNotExist:
            return Response({"detail": "Sale not found."}, status=404)
        buffer = generate_receipt_pdf(sale)
        return FileResponse(buffer, as_attachment=False,
                            filename=f"receipt_{sale.id}.pdf",
                            content_type="application/pdf")
