from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Avg, F
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta
from utils.permissions import IsManager
from apps.sales.models import Sale, SaleItem
from apps.payments.models import Payment
from apps.inventory.models import Inventory
from apps.auth_users.models import User


def _parse_range(request):
    """Return (start, end) datetimes from ?start=&end= or default to last 30 days."""
    end   = timezone.now()
    start = end - timedelta(days=30)
    if request.query_params.get("start"):
        from django.utils.dateparse import parse_datetime, parse_date
        raw = request.query_params["start"]
        start = parse_datetime(raw) or timezone.make_aware(
            timezone.datetime.combine(parse_date(raw), timezone.datetime.min.time())
        )
    if request.query_params.get("end"):
        raw = request.query_params["end"]
        end = parse_datetime(raw) or timezone.make_aware(
            timezone.datetime.combine(parse_date(raw), timezone.datetime.max.time())
        )
    return start, end


class DailySalesReportView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        start, end = _parse_range(request)
        data = (
            Sale.objects.filter(created_at__range=(start, end), status="completed")
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(
                total_sales=Sum("total_amount"),
                num_transactions=Count("id"),
                avg_sale=Avg("total_amount"),
            )
            .order_by("date")
        )
        return Response(list(data))


class MonthlySalesReportView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        data = (
            Sale.objects.filter(status="completed")
            .annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(
                total_sales=Sum("total_amount"),
                num_transactions=Count("id"),
            )
            .order_by("-month")[:12]
        )
        return Response(list(data))


class TopProductsReportView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        start, end = _parse_range(request)
        limit = int(request.query_params.get("limit", 10))
        data = (
            SaleItem.objects.filter(
                sale__created_at__range=(start, end),
                sale__status="completed",
            )
            .values(product_name=F("product__name"), p_id=F("product__id"))
            .annotate(
                total_qty=Sum("quantity"),
                total_revenue=Sum(F("quantity") * F("unit_price")),
            )
            .order_by("-total_qty")[:limit]
        )
        return Response(list(data))


class CashierPerformanceView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        start, end = _parse_range(request)
        data = (
            Sale.objects.filter(created_at__range=(start, end), status="completed")
            .values(cashier=F("user__username"), cashier_id=F("user__id"))
            .annotate(
                total_sales=Sum("total_amount"),
                num_transactions=Count("id"),
            )
            .order_by("-total_sales")
        )
        return Response(list(data))


class PaymentMethodBreakdownView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        start, end = _parse_range(request)
        data = (
            Payment.objects.filter(created_at__range=(start, end))
            .values("method")
            .annotate(
                total=Sum("amount_paid"),
                count=Count("id"),
            )
            .order_by("-total")
        )
        return Response(list(data))


class SummaryDashboardView(APIView):
    """Quick KPIs for the dashboard cards."""
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)

        today_sales = Sale.objects.filter(
            created_at__date=today, status="completed"
        ).aggregate(total=Sum("total_amount"), count=Count("id"))

        month_sales = Sale.objects.filter(
            created_at__date__gte=month_start, status="completed"
        ).aggregate(total=Sum("total_amount"), count=Count("id"))

        low_stock_count = Inventory.objects.filter(
            quantity__lte=F("low_stock_threshold")
        ).count()

        return Response({
            "today": {
                "revenue":      today_sales["total"]  or 0,
                "transactions": today_sales["count"]  or 0,
            },
            "this_month": {
                "revenue":      month_sales["total"]  or 0,
                "transactions": month_sales["count"]  or 0,
            },
            "low_stock_items": low_stock_count,
            "total_products":  Sale.objects.values("items__product").distinct().count(),
        })


class InventoryReportView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        items = Inventory.objects.select_related("product__category").values(
            "product__name",
            "product__category__name",
            "product__price",
            "quantity",
            "low_stock_threshold",
        ).order_by("quantity")
        result = [
            {
                "product":    i["product__name"],
                "category":   i["product__category__name"],
                "price":      i["product__price"],
                "quantity":   i["quantity"],
                "threshold":  i["low_stock_threshold"],
                "is_low":     i["quantity"] <= i["low_stock_threshold"],
            }
            for i in items
        ]
        return Response(result)
