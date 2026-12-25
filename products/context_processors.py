from .models import Category


def category_data(request):
    return {
        'category_items':Category.objects.filter(is_active=True)
    }

def count(request):
    return {
        'active_count':Category.objects.filter(is_active=True)
    }