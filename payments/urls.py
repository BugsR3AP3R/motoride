from django.urls import path
from . import views

urlpatterns = [
    path('buy/',                    views.buy_credits,       name='buy_credits'),
    path('initiate/',               views.initiate_payment,  name='initiate_payment'),
    path('confirm/<int:txn_id>/',   views.confirm_payment,   name='confirm_payment'),
    path('history/',                views.transaction_history, name='transaction_history'),
]
