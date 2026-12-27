from django.urls import path, include
# pyrefly: ignore[missing-import]
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name="home"),
    path('products/cheap/', views.cheap_products, name="cheap_products"),
    path('products/discount/', views.discount_price, name='discount_price'),
    path('products/product_list/', views.product_list, name='product_list'),
    path('products/<slug:slug>/', views.product_details, name='product_details'),
    path('categories/<slug:category_slug>', views.category_products, name='category_products'),
    ]