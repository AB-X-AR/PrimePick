from django.urls import path, include
# pyrefly: ignore[missing-import]
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path('products/cheap/', views.cheap_products, name="cheap_products"),
    ]