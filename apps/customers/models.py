from django.db import models


class Customer(models.Model):
    name           = models.CharField(max_length=255)
    phone          = models.CharField(max_length=30, unique=True, null=True, blank=True)
    email          = models.EmailField(unique=True, null=True, blank=True)
    address        = models.TextField(blank=True)
    loyalty_points = models.IntegerField(default=0)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "customers"
        ordering = ["name"]

    def __str__(self):
        return self.name
