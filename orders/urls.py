from django.urls import path, include
from . import views
app_name = 'orders'

urlpatterns = [
    path('place_order', views.order_view, name='order_view'),
]