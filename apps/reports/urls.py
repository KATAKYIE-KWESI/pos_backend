from django.urls import path
from .views import (
    DailySalesReportView,
    MonthlySalesReportView,
    TopProductsReportView,
    CashierPerformanceView,
    PaymentMethodBreakdownView,
    SummaryDashboardView,
    InventoryReportView,
)

urlpatterns = [
    path("dashboard/",          SummaryDashboardView.as_view(),       name="report-dashboard"),
    path("sales/daily/",        DailySalesReportView.as_view(),       name="report-daily"),
    path("sales/monthly/",      MonthlySalesReportView.as_view(),     name="report-monthly"),
    path("products/top/",       TopProductsReportView.as_view(),      name="report-top-products"),
    path("cashiers/",           CashierPerformanceView.as_view(),     name="report-cashiers"),
    path("payments/breakdown/", PaymentMethodBreakdownView.as_view(), name="report-payments"),
    path("inventory/",          InventoryReportView.as_view(),        name="report-inventory"),
]
