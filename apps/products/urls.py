from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import CategoryViewSet, ProductViewSet

router = SimpleRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("",           ProductViewSet,  basename="product")

# Combine them directly instead of using include()
urlpatterns = router.urls