from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from apps.cart.cart import Cart
from apps.main.models import SiteSettings
from apps.utils.whatsapp import build_order_whatsapp_link
from .forms import CheckoutForm
from .models import Order, OrderItem

SHIPPING_FEE = 200


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Your cart is empty.')
        return redirect('products:product-list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            customer = form.save()
            subtotal = cart.get_total_price()

            order = Order.objects.create(
                customer=customer,
                subtotal=subtotal,
                shipping_fee=SHIPPING_FEE,
                total_amount=subtotal + SHIPPING_FEE,
                payment_method=form.cleaned_data['payment_method'],
                notes=form.cleaned_data['notes'],
            )
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    product_title=item['product'].title,
                    price=item['price'],
                    quantity=item['quantity'],
                )

            cart.clear()

            site = SiteSettings.load()
            whatsapp_link = build_order_whatsapp_link(site.whatsapp_number, order)
            order.whatsapp_sent = True
            order.save(update_fields=['whatsapp_sent'])

            return render(request, 'orders/order_success.html', {
                'order': order,
                'whatsapp_link': whatsapp_link,
            })
    else:
        form = CheckoutForm()

    return render(request, 'orders/checkout.html', {'form': form, 'cart': cart, 'shipping_fee': SHIPPING_FEE})


def order_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    site = SiteSettings.load()
    whatsapp_link = build_order_whatsapp_link(site.whatsapp_number, order)
    return render(request, 'orders/order_success.html', {'order': order, 'whatsapp_link': whatsapp_link})
