from django.urls import path
from . import views

urlpatterns = [
    path('',         views.landing,      name='landing'),
    path('login/',   views.LoginView.as_view(),    name='login'),
    path('register/',views.RegisterView.as_view(), name='register'),
    path('logout/',  views.logout_view,  name='logout'),
    path('dashboard/',        views.dashboard,        name='dashboard'),
    path('dashboard/client/', views.client_dashboard, name='client_dashboard'),
    path('dashboard/driver/', views.driver_dashboard, name='driver_dashboard'),
    path('profile/',          views.profile,          name='profile'),
]
