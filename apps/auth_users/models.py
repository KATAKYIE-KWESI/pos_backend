from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ("admin",   "Admin"),
        ("manager", "Manager"),
        ("cashier", "Cashier"),
    ]
    role       = models.CharField(max_length=20, choices=ROLE_CHOICES, default="cashier")
    phone      = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users"
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.username} ({self.role})"
