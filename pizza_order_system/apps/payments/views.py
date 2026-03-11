from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Order, OrderItem


@login_required
def payment_view(request):
    cart = request.session.get('cart', [])

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')

        total_price = sum(item['price'] * item['quantity'] for item in cart)

        order = Order.objects.create(
            customer=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            payment_method=payment_method,
            total_price=total_price,
            status='pending'
        )

        for item in cart:
            order_item = OrderItem.objects.create(
                order=order,
                pizza=item['pizza'],
                size=item['size'],
                quantity=item['quantity'],
                price=item['price']
            )

            if 'toppings' in item:
                order_item.toppings.set(item['toppings'])

        # xóa giỏ hàng
        request.session['cart'] = []

        return redirect('order_history')

    total_price = sum(item['price'] * item['quantity'] for item in cart)

    return render(request, 'orders/payment.html', {
        'cart': cart,
        'total_price': total_price
    })