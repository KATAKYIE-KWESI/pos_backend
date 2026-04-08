import django_filters
from .models import Product


class ProductFilter(django_filters.FilterSet):
    name     = django_filters.CharFilter(lookup_expr="icontains")
    barcode  = django_filters.CharFilter(lookup_expr="icontains")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")

    class Meta:
        model   = Product
        fields  = ["category", "is_active", "name", "barcode", "min_price", "max_price"]
