from django.db.models import Sum
from .models import CartItem # type: ignore


def cart_count(request):
    total_items = 0
    if request.user.is_authenticated:
        result = CartItem.objects.filter(cart__user=request.user).aggregate(total=Sum('quantity'))
        total_items = result['total'] or 0
    return {'total_items':total_items}