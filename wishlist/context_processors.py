from .models import WishlistItem  # type: ignore


def wishlist_count(request):
    wish_total = 0
    if request.user.is_authenticated:
        wish_total = WishlistItem.objects.filter(wishlist__user=request.user).count()
    return {'wish_total': wish_total}
