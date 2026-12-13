from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from cart.models import Cart, CartItem
from products.models import Products
from django.contrib.auth.decorators import login_required
from django.contrib import messages
# Create your views here.

@login_required
def add_to_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        product = get_object_or_404(Products, id=product_id)
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cartitem, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if not created:
            cartitem.quantity += 1
            cartitem.save()

        
        messages.success(request, f"{product.title} added to your cart!")

    return redirect(request.META.get('HTTP_REFERER', 'products:home'))

@login_required
def cart_detail(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cartitems = cart.items.select_related('product')
    return render(request, 'cart/cart_detail.html', {'cart': cart, 'cartitems': cartitems})

@login_required
def remove_from_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        cart_item.delete()
    return redirect('cart:cart_detail')

@login_required
def update_cart_item(request, item_id):
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity'))
            if quantity < 1:
                return redirect('cart:cart_detail')

            cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
            cart_item.quantity = quantity
            cart_item.save()
        except ValueError:
            pass
    return redirect('cart:cart_detail')

    
        