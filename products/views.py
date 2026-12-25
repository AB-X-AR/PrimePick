from django.shortcuts import render, get_object_or_404
from products.models import Products, Category
from decimal import Decimal
# Create your views here.

def home(request):
    featured_products = Products.objects.filter(is_active=True).order_by('-updated_at')[:10]
    return render(request, "products/home.html", {'featured_products':featured_products})

def product_list(request):
    products = Products.objects.all()
    return render(request, 'products/product_list.html', {'products':products})

def cheap_products(request):
    products = Products.objects.filter(price__lt=Decimal('10.00'),is_active=True,stock__gt=0).order_by('price')
    return render(request, 'products/product_cheapdeals.html', {'products':products})

def men_carosel(request):
    men_products = Products.objects.filter(category='Fashion',gender='M')
    return render(request, 'products/home.html', {'men_products':men_products})

def discount_price(request):
    products = Products.objects.filter(discount_price__isnull=False)
    return render(request, 'products/product_discounts.html', {'products':products})

def product_details(request, slug):
    product = get_object_or_404(Products, slug=slug, is_active=True)
    #variants = product.variant.all()
    related_products = Products.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        #'variants': variants,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)

