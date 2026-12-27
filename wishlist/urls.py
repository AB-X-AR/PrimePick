from django.urls import path
from . import views

app_name = 'wishlist'

urlpatterns = [
    path('', views.wishlist_detail, name='wishlist_detail'),
    path('addtowishlist/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wish_remove/<int:item_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('wish_update/<int:item_id>/', views.update_wishlist_item, name='update_wishlist_item'),
]
