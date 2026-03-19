from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from . import api_views

urlpatterns = [
    path('token/',   obtain_auth_token,        name='api_token'),
    path('me/',      api_views.MeView.as_view(), name='api_me'),
    path('profile/', api_views.ProfileUpdateView.as_view(), name='api_profile'),
]
