from django.urls import path
from . import views

urlpatterns = [
    path('new/',                    views.new_offer,          name='new_offer'),
    path('<int:pk>/track/',         views.track_ride,         name='track_ride'),
    path('<int:pk>/detail/',        views.offer_detail,       name='offer_detail'),
    path('<int:pk>/accept/',        views.accept_offer,       name='accept_offer'),
    path('<int:pk>/counter/',       views.counter_offer,      name='counter_offer'),
    path('<int:pk>/client-accept/', views.client_accept_counter, name='client_accept_counter'),
    path('<int:pk>/start/',         views.start_ride,         name='start_ride'),
    path('<int:pk>/complete/',      views.complete_ride,      name='complete_ride'),
    path('<int:pk>/cancel/',        views.cancel_ride,        name='cancel_ride'),
    path('<int:pk>/active/',        views.active_ride,        name='active_ride'),
    path('<int:pk>/rate/',          views.rate_ride,          name='rate_ride'),
    path('history/',                views.ride_history,       name='ride_history'),
    path('api/nearby-drivers/',     views.nearby_drivers_api, name='nearby_drivers_api'),
    path('api/toggle-availability/',views.toggle_availability,name='toggle_availability'),
    path('api/update-location/',    views.update_location,    name='update_location'),
]
