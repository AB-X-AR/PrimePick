from products.models import Products

def home():
    featured_products = Products.objects.filter(is_active=True).order_by('-updated_at')[:10]
    print(featured_products)
    return featured_products

print(home())