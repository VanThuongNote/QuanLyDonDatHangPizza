from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .api_views import register_api, login_api, profile_api

urlpatterns = [
    path('register/', register_api, name='api_register'),
    path('login/', login_api, name='api_login'),
    path('profile/', profile_api, name='api_profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
