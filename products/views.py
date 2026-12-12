from django.shortcuts import render
from products.models import Products, Category
from decimal import Decimal
# Create your views here.

def home(request):
    return render(request, "products/home.html")

def cheap_products(request):
    products = Products.objects.filter(price__lt=Decimal('10.00'),is_active=True,stock__gt=0).order_by('price')
    return render(request, 'products/product_cheapdeals.html', {'products':products})
