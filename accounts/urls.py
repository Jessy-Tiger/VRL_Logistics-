from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from accounts.views import RegisterView, LoginView, LogoutView, UserProfileView
from accounts.frontend_views import landing, login_view, customer_dashboard, admin_dashboard, driver_dashboard

urlpatterns = [
    # API Endpoints
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='api_login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
