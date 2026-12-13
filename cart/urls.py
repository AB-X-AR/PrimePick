from django.urls import path, include
from . import views


app_name = 'cart'

urlpatterns = [
    path('addtocart/', views.add_to_cart, name='add_to_cart'),
    path('', views.cart_detail, name='cart_detail'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update/<int:item_id>/<str:action>/', views.update_cart_item, name='update_cart_item'),

]