from django.urls import path
from . import views

urlpatterns = [
    path('initiate/', views.initiate_payment,  name='api_initiate_payment'),
    path('balance/',  views.balance_api,        name='api_balance'),
]
