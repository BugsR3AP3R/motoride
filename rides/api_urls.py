from django.urls import path
from . import views

urlpatterns = [
    path('nearby-drivers/',      views.nearby_drivers_api, name='api_nearby_drivers'),
    path('toggle-availability/', views.toggle_availability, name='api_toggle_availability'),
    path('update-location/',     views.update_location,     name='api_update_location'),
]
