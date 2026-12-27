from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Products
from wishlist.models import Wishlist, WishlistItem


@login_required
def add_to_wishlist(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        if not product_id:
            return redirect(request.META.get('HTTP_REFERER') or 'products:home')

        product = get_object_or_404(Products, id=product_id)
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        wishlistitem, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product,
        )

        if not created:
            wishlistitem.quantity += 1
            wishlistitem.save()

        messages.success(request, f"{product.title} added to your wishlist!")

    return redirect(request.META.get('HTTP_REFERER') or 'products:home')


@login_required
def wishlist_detail(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    wishlistitems = wishlist.items.select_related('product')
    return render(
        request,
        'wishlist/wishlist_detail.html',
        {'wishlist': wishlist, 'wishlistitems': wishlistitems},
    )


@login_required
def remove_from_wishlist(request, item_id):
    if request.method == 'POST':
        wishlist_item = get_object_or_404(
            WishlistItem,
            id=item_id,
            wishlist__user=request.user,
        )
        wishlist_item.delete()
    return redirect('wishlist:wishlist_detail')


@login_required
def update_wishlist_item(request, item_id):
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity'))
        except (TypeError, ValueError):
            return redirect('wishlist:wishlist_detail')

        if quantity < 1:
            return redirect('wishlist:wishlist_detail')

        wishlist_item = get_object_or_404(
            WishlistItem,
            id=item_id,
            wishlist__user=request.user,
        )
        wishlist_item.quantity = quantity
        wishlist_item.save()

    return redirect('wishlist:wishlist_detail')
