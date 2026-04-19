from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.orders.models import Order, OrderItem
from .models import Payment
from apps.orders.services.notification_service import NotificationService


@login_required
def payment_view(request):
    cart = request.session.get('cart', [])

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')

        total_price = sum(item.get('price', 0) * item.get('quantity', 1) for item in cart)

        order = Order.objects.create(
            customer=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            delivery_method=address and 'delivery' or 'pickup',  # Set delivery method based on address
            total_price=total_price,
            status='pending'
        )

        # Create orderitems
        for item in cart:
            order_item = OrderItem.objects.create(
                order=order,
                pizza=item.get('pizza'),
                drink=item.get('drink'),
                side_dish=item.get('side_dish'),
                product_type=item.get('product_type', 'pizza'),
                size=item.get('size'),
                quantity=item.get('quantity', 1),
                price=item.get('price', 0)
            )

            if 'toppings' in item:
                order_item.toppings.set(item['toppings'])

        # Create payment record
        Payment.objects.create(
            order=order,
            method=payment_method,
            amount=total_price,
            is_paid=False
        )
        
        # Send notifications
        notify_roles = ['customer', 'service']
        if order.delivery_method == 'delivery':
            notify_roles.append('delivery')

        NotificationService.send_notification(
            order=order,
            notification_type='order_placed',
            notify_roles=notify_roles
        )

        # Clear cart
        request.session['cart'] = []
        messages.success(request, '✅ Đơn hàng đã được tạo thành công! Vui lòng chờ xác nhận.')

        return redirect('order_history')

    total_price = sum(item.get('price', 0) * item.get('quantity', 1) for item in cart)

    return render(request, 'orders/payment.html', {
        'cart': cart,
        'total': total_price
    })