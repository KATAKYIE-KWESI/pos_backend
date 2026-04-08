from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/",         admin.site.urls),
    path("api/auth/",      include("apps.auth_users.urls")),
    path("api/products/",  include("apps.products.urls")),
    path("api/inventory/", include("apps.inventory.urls")),
    path("api/sales/",     include("apps.sales.urls")),
    path("api/payments/",  include("apps.payments.urls")),
    path("api/customers/", include("apps.customers.urls")),
    path("api/reports/",   include("apps.reports.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
