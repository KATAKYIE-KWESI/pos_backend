from django.db import models


class Category(models.Model):
    name       = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table  = "categories"
        ordering  = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    name        = models.CharField(max_length=255)
    category    = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="products",
    )
    price       = models.DecimalField(max_digits=10, decimal_places=2)
    barcode     = models.CharField(max_length=100, unique=True, null=True, blank=True)
    image       = models.ImageField(upload_to="products/", null=True, blank=True)
    description = models.TextField(blank=True)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table  = "products"
        ordering  = ["name"]

    def __str__(self):
        return self.name
