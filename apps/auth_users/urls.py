from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import LoginView, LogoutView, UserMeView, UserListCreateView, UserDetailView

urlpatterns = [
    path("login/",          LoginView.as_view(),          name="auth-login"),
    path("logout/",         LogoutView.as_view(),          name="auth-logout"),
    path("token/refresh/",  TokenRefreshView.as_view(),    name="token-refresh"),
    path("me/",             UserMeView.as_view(),          name="auth-me"),
    path("users/",          UserListCreateView.as_view(),  name="user-list"),
    path("users/<int:pk>/", UserDetailView.as_view(),      name="user-detail"),
]
