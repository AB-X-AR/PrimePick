from django.contrib.auth.decorators import login_required
from .models import Category # type: ignore
from django.db.models import Sum

def category_data(request):
    return {
        'category_items':Category.objects.filter(is_active=True)
    }

def count(request):
    return {
        'active_count':Category.objects.filter(is_active=True)
    }


