from django.shortcuts import render, redirect
from django.contrib import messages
# Create your views here.
# apps/orders/views/order_view.py
from .models import Order, OrderItem,Pizza
from django.shortcuts import render, get_object_or_404, redirect
from apps.products.models import Pizza, Topping

class OrderService:
    @staticmethod
    def create_order(customer, items_data, total_price):
        """Tạo đơn hàng mới (US-03)"""
        order = Order.objects.create(
            customer=customer,
            total_price=total_price,
            status='pending'
        )
        
        for item in items_data:
            order_item = OrderItem.objects.create(
                order=order,
                pizza=item['pizza'],
                size=item['size'],
                quantity=item['quantity'],
                price=item['price']
            )
            if 'toppings' in item:
                order_item.toppings.set(item['toppings'])
        
        return order

    @staticmethod
    def update_order_status(order_id, status, cancel_reason=None):
        """Cập nhật trạng thái đơn hàng (US-08, US-09)"""
        order = Order.objects.get(id=order_id)
        order.status = status
        if cancel_reason:
            order.cancel_reason = cancel_reason
        order.save()
        return order

    @staticmethod
    def get_customer_orders(customer):
        return Order.objects.filter(customer=customer).order_by('-created_at')

def cart_view(request):

    cart = request.session.get("cart", [])

    cart_items = []
    total = 0
    topping_names = {
        "pho_mai": "Phô mai",
        "thit_bo": "Thịt bò",
        "tom": "Tôm",
        "thanh_cua": "Thanh cua",
        "nam_dui_ga": "Nấm đùi gà",
        "nam_kim_cham": "Nấm kim châm"
    }
    for index, item in enumerate(cart):
        pizza = Pizza.objects.get(id=item["pizza_id"])

        quantity = item.get("quantity", 1)

        price = pizza.base_price * quantity
        toppings = []
        for t in item.get("toppings", []):
            toppings.append(topping_names.get(t, t))

        cart_items.append({
            "index": index,
            "pizza": pizza,
            "size": item.get("size"),
            "toppings": toppings,
            "quantity": quantity,
            "price": price
        })

        total += price
    # ✅ TÍNH SỐ LƯỢNG TRONG GIỎ
    cart_count = sum(item.get("quantity", 1) for item in cart)
    context = {
        "cart_items": cart_items,
        "total": total
    }

    return render(request, "orders/cart.html", context)

def order_history_view(request):
    """Xem lịch sử đơn hàng của khách (US-06)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    orders = OrderService.get_customer_orders(request.user)
    return render(request, 'orders/history.html', {'orders': orders})

def kitchen_view(request):
    """Giao diện nhà bếp cho nhân viên (US-07, US-08)"""

    if not request.user.is_authenticated:
        return redirect('login')

    # chỉ nhân viên mới vào được
    if not request.user.is_staff:
        return redirect('home')

    # Lấy đơn chưa hoàn tất
    orders = Order.objects.exclude(
        status__in=['completed', 'cancelled']
    ).order_by('created_at')

    return render(request, 'orders/kitchen.html', {
        'orders': orders
    })

def pizza_detail(request, pizza_id):
    pizza = get_object_or_404(Pizza, id=pizza_id)
    toppings = Topping.objects.all()

    return render(request, 'products/pizza_detail.html', {
        'pizza': pizza,
        'toppings': toppings
    })

def add_to_cart(request):
    if request.method == "POST":

        pizza_id = request.POST.get("pizza_id")
        size = request.POST.get("size")
        toppings = request.POST.getlist("toppings")

        cart = request.session.get("cart", [])

        found = False

        for item in cart:
            if item["pizza_id"] == pizza_id:
                item["quantity"] += 1
                found = True
                break

        if not found:
            cart.append({
                "pizza_id": pizza_id,
                "size": size,
                "toppings": toppings,
                "quantity": 1
            })

        request.session["cart"] = cart
        request.session.modified = True
        messages.success(request, "🍕 Đã thêm pizza vào giỏ hàng!")
        return redirect("menu")

def payment_view(request):
    return render(request, 'orders/payment.html')

def remove_from_cart(request, index):

    cart = request.session.get("cart", [])

    if index < len(cart):
        cart.pop(index)

    request.session["cart"] = cart

    return redirect("cart")

def home_view(request):
    # Hàm này bảo Django: "Khi ai đó vào trang chủ, hãy lấy file home.html ra"
    return render(request, 'home.html')