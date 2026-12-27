from django.shortcuts import render, get_object_or_404
from products.models import Products, Category
from decimal import Decimal
from django.db.models import Q
# Create your views here.

def home(request):
    featured_products = Products.objects.filter(is_active=True).order_by('-updated_at')[:10]
    nav_categories = Category.objects.all()
    # Fetch recently viewed products while preserving the exact session order
    recently_viewed_ids = request.session.get('recently_viewed', [])
    products_by_id = Products.objects.filter(id__in=recently_viewed_ids, is_active=True).in_bulk()
    recently_viewed = [products_by_id[pid] for pid in recently_viewed_ids if pid in products_by_id]

    return render(request, "products/home.html", {'featured_products':featured_products, 'recently_viewed':recently_viewed, 'nav_categories':nav_categories})

def product_list(request):
    products = Products.objects.all()
    return render(request, 'products/product_list.html', {'products':products})

def affordable_products(request):
    products = Products.objects.filter(price__lt=Decimal('10.00'),is_active=True,stock__gt=0).order_by('price')
    return render(request, 'products/product_affordabledeals.html', {'products':products})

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
    recently_viewed_ids = request.session.get('recently_viewed', [])

    # Remove product.id if it's already in the list so we can move it to the front
    if product.id in recently_viewed_ids:
        recently_viewed_ids.remove(product.id)
    
    # Insert current product ID at index 0 (most recent) and cap at 10 items
    recently_viewed_ids.insert(0, product.id)
    recently_viewed_ids = recently_viewed_ids[:10]

    request.session['recently_viewed'] = recently_viewed_ids # Save back to session
    context = {
        'product': product,
        #'variants': variants,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)

def category_products(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug, is_active=True)
    products = Products.objects.filter(category=category, is_active=True).order_by('-updated_at')

    return render(request, 'products/categories_page.html', {'products':products, 'category':category})

def search_products(request):

    search_query = request.GET.get('q', '').strip()
    if search_query:
        products = Products.objects.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query),
            is_active=True
        ).distinct()
    else:
        products = Products.objects.none()

    return render(request, 'products/search_results.html', {'products':products, 'search_query':search_query})

'''
def advanced_search(request):
    

'''    