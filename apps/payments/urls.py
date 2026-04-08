from django.urls import path

from . import views
from .views import (
    PaymentListView,
    PaymentDetailView,
    InitiateMomoView,
    paystack_webhook, VerifyPaymentView
)

urlpatterns = [
    path('', PaymentListView.as_view(), name='payment-list'),
    path('<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),

    # Paystack Specific
    path('initiate-momo/', InitiateMomoView.as_view(), name='initiate-momo'),
    path('webhook/', paystack_webhook, name='paystack-webhook'),
    path('verify/<str:reference>/', VerifyPaymentView.as_view()),
    path('submit-otp/', views.submit_otp, name='submit-otp'),
]