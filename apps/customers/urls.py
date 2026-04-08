from django.urls import path
from rest_framework.routers import SimpleRouter # Use SimpleRouter to avoid collisions
from .views import CustomerViewSet

router = SimpleRouter()
router.register("", CustomerViewSet, basename="customer")

urlpatterns = router.urls