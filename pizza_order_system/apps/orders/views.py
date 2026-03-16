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
    from apps.products.models import Drink, SideDish
    
    for index, item in enumerate(cart):
        product_type = item.get("product_type", "pizza")
        quantity = item.get("quantity", 1)
        
        if product_type == "pizza":
            pizza = Pizza.objects.get(id=item["pizza_id"])

            price = pizza.base_price * quantity
            toppings = []
            for t in item.get("toppings", []):
                toppings.append(topping_names.get(t, t))

            cart_items.append({
                "index": index,
                "product_type": "pizza",
                "product": pizza,
                "size": item.get("size"),
                "toppings": toppings,
                "quantity": quantity,
                "price": price
            })

            total += price
            
        elif product_type == "drink":
            drink = Drink.objects.get(id=item["drink_id"])
            price = drink.price * quantity

            cart_items.append({
                "index": index,
                "product_type": "drink",
                "product": drink,
                "quantity": quantity,
                "price": price
            })

            total += price
            
        elif product_type == "side_dish":
            side_dish = SideDish.objects.get(id=item["side_dish_id"])
            price = side_dish.price * quantity

            cart_items.append({
                "index": index,
                "product_type": "side_dish",
                "product": side_dish,
                "quantity": quantity,
                "price": price
            })

            total += price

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

def order_detail_view(request, order_id):
    """Xem chi tiết đơn hàng (US-06 Enhancement)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Chỉ xem được đơn của mình hoặc nếu là staff
    order = get_object_or_404(Order, id=order_id)
    
    if order.customer != request.user and not request.user.is_staff:
        messages.error(request, "Bạn không có quyền xem đơn hàng này!")
        return redirect('order_history')
    
    order_items = OrderItem.objects.filter(order=order)
    
    context = {
        'order': order,
        'order_items': order_items
    }
    return render(request, 'orders/order_detail.html', context)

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
        product_type = request.POST.get("product_type", "pizza")  # pizza, drink, side_dish
        
        cart = request.session.get("cart", [])
        found = False

        if product_type == "pizza":
            pizza_id = request.POST.get("pizza_id")
            size = request.POST.get("size")
            toppings = request.POST.getlist("toppings")

            for item in cart:
                if item.get("product_type") == "pizza" and item.get("pizza_id") == int(pizza_id):
                    item["quantity"] += 1
                    found = True
                    break

            if not found:
                cart.append({
                    "product_type": "pizza",
                    "pizza_id": int(pizza_id),
                    "size": size,
                    "toppings": toppings,
                    "quantity": 1
                })
            
            messages.success(request, "🍕 Đã thêm pizza vào giỏ hàng!")

        elif product_type == "drink":
            drink_id = request.POST.get("drink_id")
            quantity = int(request.POST.get("quantity", 1))

            for item in cart:
                if item.get("product_type") == "drink" and item.get("drink_id") == int(drink_id):
                    item["quantity"] += quantity
                    found = True
                    break

            if not found:
                cart.append({
                    "product_type": "drink",
                    "drink_id": int(drink_id),
                    "quantity": quantity
                })
            
            messages.success(request, "🥤 Đã thêm nước uống vào giỏ hàng!")

        elif product_type == "side_dish":
            side_dish_id = request.POST.get("side_dish_id")
            quantity = int(request.POST.get("quantity", 1))

            for item in cart:
                if item.get("product_type") == "side_dish" and item.get("side_dish_id") == int(side_dish_id):
                    item["quantity"] += quantity
                    found = True
                    break

            if not found:
                cart.append({
                    "product_type": "side_dish",
                    "side_dish_id": int(side_dish_id),
                    "quantity": quantity
                })
            
            messages.success(request, "🍟 Đã thêm món khác vào giỏ hàng!")

        request.session["cart"] = cart
        return redirect("menu")

def payment_view(request):
    """Hiển thị trang thanh toán với tóm tắt đơn hàng"""
    if not request.user.is_authenticated:
        messages.error(request, 'Bạn cần đăng nhập để thanh toán')
        return redirect('login')
    
    from apps.products.models import Drink, SideDish
    
    cart = request.session.get("cart", [])
    
    if not cart:
        messages.error(request, 'Giỏ hàng của bạn trống')
        return redirect('cart')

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
        product_type = item.get("product_type", "pizza")
        quantity = item.get("quantity", 1)
        
        if product_type == "pizza":
            pizza = Pizza.objects.get(id=item["pizza_id"])

            price = pizza.base_price * quantity
            toppings = []
            for t in item.get("toppings", []):
                toppings.append(topping_names.get(t, t))

            cart_items.append({
                "index": index,
                "product_type": "pizza",
                "product": pizza,
                "size": item.get("size"),
                "toppings": toppings,
                "quantity": quantity,
                "price": price
            })

            total += price
            
        elif product_type == "drink":
            drink = Drink.objects.get(id=item["drink_id"])
            price = drink.price * quantity

            cart_items.append({
                "index": index,
                "product_type": "drink",
                "product": drink,
                "quantity": quantity,
                "price": price
            })

            total += price
            
        elif product_type == "side_dish":
            side_dish = SideDish.objects.get(id=item["side_dish_id"])
            price = side_dish.price * quantity

            cart_items.append({
                "index": index,
                "product_type": "side_dish",
                "product": side_dish,
                "quantity": quantity,
                "price": price
            })

            total += price

    context = {
        "cart_items": cart_items,
        "total": total
    }

    return render(request, 'orders/payment.html', context)

def process_payment(request):
    """Xử lý thanh toán đơn hàng"""
    if request.method != 'POST':
        return redirect('payment')
    
    if not request.user.is_authenticated:
        messages.error(request, 'Bạn cần đăng nhập để thanh toán')
        return redirect('login')
    
    # Lấy dữ liệu từ form
    full_name = request.POST.get('full_name', '')
    phone = request.POST.get('phone', '')
    address = request.POST.get('address', '')
    payment_method = request.POST.get('payment_method', 'cod')
    
    # Validate
    if not full_name or not phone or not address:
        messages.error(request, 'Vui lòng điền đầy đủ thông tin giao hàng')
        return redirect('payment')
    
    # Lấy giỏ hàng từ session
    cart = request.session.get('cart', [])
    
    if not cart:
        messages.error(request, 'Giỏ hàng của bạn trống')
        return redirect('cart')
    
    # Tính tổng tiền
    total_price = 0
    items_data = []
    
    from apps.products.models import Drink, SideDish
    import uuid
    
    for item in cart:
        product_type = item.get('product_type', 'pizza')
        quantity = item.get('quantity', 1)
        
        try:
            if product_type == 'pizza':
                pizza = Pizza.objects.get(id=item['pizza_id'])
                size = item.get('size', 'M')
                
                # Lấy giá theo size
                pizza_size = pizza.sizes.filter(size__size=size).first()
                if pizza_size:
                    price = pizza_size.price * quantity
                else:
                    price = pizza.base_price * quantity
                
                total_price += price
                
                items_data.append({
                    'product_type': 'pizza',
                    'pizza': pizza,
                    'size': size,
                    'quantity': quantity,
                    'price': price,
                    'toppings': item.get('toppings', [])
                })
                
            elif product_type == 'drink':
                drink = Drink.objects.get(id=item['drink_id'])
                price = drink.price * quantity
                total_price += price
                
                items_data.append({
                    'product_type': 'drink',
                    'drink': drink,
                    'quantity': quantity,
                    'price': price
                })
                
            elif product_type == 'side_dish':
                side_dish = SideDish.objects.get(id=item['side_dish_id'])
                price = side_dish.price * quantity
                total_price += price
                
                items_data.append({
                    'product_type': 'side_dish',
                    'side_dish': side_dish,
                    'quantity': quantity,
                    'price': price
                })
        except (Pizza.DoesNotExist, Drink.DoesNotExist, SideDish.DoesNotExist):
            continue
    
    if total_price <= 0:
        messages.error(request, 'Lỗi tính toán giá')
        return redirect('cart')
    
    # Tạo đơn hàng
    order = Order.objects.create(
        customer=request.user,
        total_price=total_price,
        status='pending'
    )
    
    # Thêm các items vào order
    for item_data in items_data:
        if item_data['product_type'] == 'pizza':
            order_item = OrderItem.objects.create(
                order=order,
                product_type='pizza',
                pizza=item_data['pizza'],
                size=item_data['size'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
            if item_data.get('toppings'):
                # Need to get Topping objects from the string codes
                toppings_list = []
                for topping_code in item_data['toppings']:
                    try:
                        topping = Topping.objects.filter(code=topping_code).first()
                        if topping:
                            toppings_list.append(topping)
                    except:
                        pass
                order_item.toppings.set(toppings_list)
                
        elif item_data['product_type'] == 'drink':
            OrderItem.objects.create(
                order=order,
                product_type='drink',
                drink=item_data['drink'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
            
        elif item_data['product_type'] == 'side_dish':
            OrderItem.objects.create(
                order=order,
                product_type='side_dish',
                side_dish=item_data['side_dish'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
    
    # Tạo payment record
    try:
        from apps.payments.models import Payment
        import datetime
        
        # Tạo transaction ID dùng order ID + timestamp
        transaction_id = f"TXN{order.id:06d}{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Xác định trạng thái thanh toán
        is_paid = False
        if payment_method == 'cod':
            is_paid = False  # COD chưa thanh toán
        else:
            is_paid = True  # MoMo, Card được coi là thanh toán ngay
        
        payment = Payment.objects.create(
            order=order,
            method=payment_method,
            amount=total_price,
            transaction_id=transaction_id,
            is_paid=is_paid
        )
        
        # Nếu không phải COD, cập nhật trạng thái order
        if payment_method != 'cod':
            order.status = 'preparing'
            order.save()
    except Exception as e:
        messages.warning(request, f'Cảnh báo: Không tạo được record thanh toán ({str(e)})')
    
    # Xóa giỏ hàng
    request.session['cart'] = []
    
    # Redirect đến trang thành công
    return redirect('payment_success', order_id=order.id)

def payment_success_view(request, order_id):
    """Trang xác nhận thanh toán thành công"""
    try:
        order = Order.objects.get(id=order_id, customer=request.user)
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
        return redirect('home')
    
    # Lấy payment info
    try:
        from apps.payments.models import Payment
        payment = Payment.objects.get(order=order)
    except:
        payment = None
    
    # Lấy items
    items = order.items.all()
    
    context = {
        'order': order,
        'payment': payment,
        'items': items
    }
    
    return render(request, 'orders/payment_success.html', context)

def remove_from_cart(request, index):

    cart = request.session.get("cart", [])

    if index < len(cart):
        cart.pop(index)

    request.session["cart"] = cart

    return redirect("cart")

def home_view(request):
    """Trang chủ hiển thị các sản phẩm đề xuất"""
    from apps.products.models import Pizza, Drink, SideDish
    
    # Lấy các sản phẩm được đề xuất (8-10 sản phẩm được chọn ngẫu nhiên)
    recommended_pizzas = Pizza.objects.filter(is_available=True)[:4]
    recommended_drinks = Drink.objects.filter(is_available=True)[:4]
    recommended_sides = SideDish.objects.filter(is_available=True)[:4]
    
    # Kết hợp tất cả sản phẩm được đề xuất
    recommended_products = list(recommended_pizzas) + list(recommended_drinks) + list(recommended_sides)
    
    return render(request, 'home.html', {
        'recommended_products': recommended_products,
        'recommended_pizzas': recommended_pizzas,
        'recommended_drinks': recommended_drinks,
        'recommended_sides': recommended_sides
    })

def update_order_status(request, order_id, new_status):
    """Nhân viên cập nhật trạng thái đơn hàng (US-08)"""
    if request.method != 'POST':
        return redirect('kitchen')
    
    if not request.user.is_authenticated or not request.user.is_staff:
        messages.error(request, 'Bạn không có quyền cập nhật trạng thái đơn hàng')
        return redirect('kitchen')
    
    try:
        order = Order.objects.get(id=order_id)
        
        # Kiểm tra trạng thái hợp lệ
        valid_statuses = ['pending', 'preparing', 'shipping', 'completed', 'cancelled']
        if new_status not in valid_statuses:
            messages.error(request, 'Trạng thái không hợp lệ')
            return redirect('kitchen')
        
        # Không cho thay đổi nếu đã hoàn tất hoặc hủy
        if order.status in ['completed', 'cancelled']:
            messages.warning(request, 'Không thể thay đổi trạng thái đơn đã hoàn tất hoặc hủy')
            return redirect('kitchen')
        
        old_status = order.status
        order.status = new_status
        order.save()
        
        status_display = {
            'pending': '⏳ Chờ xử lý',
            'preparing': '👨‍🍳 Đang làm',
            'shipping': '🚗 Đang giao',
            'completed': '✅ Hoàn tất',
            'cancelled': '❌ Đã hủy'
        }
        
        messages.success(request, f'Cập nhật đơn #{order.id} từ {status_display[old_status]} → {status_display[new_status]}')
        
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
    
    return redirect('kitchen')

def cancel_order(request, order_id):
    """Nhân viên hủy đơn hàng trước khi chế biến (US-09)"""
    if request.method != 'POST':
        return redirect('kitchen')
    
    if not request.user.is_authenticated or not request.user.is_staff:
        messages.error(request, 'Bạn không có quyền hủy đơn hàng')
        return redirect('kitchen')
    
    try:
        order = Order.objects.get(id=order_id)
        
        # Chỉ cho hủy khi chưa chế biến
        if order.status not in ['pending']:
            messages.warning(request, 'Chỉ được hủy đơn ở trạng thái chờ xử lý')
            return redirect('kitchen')
        
        cancel_reason = request.POST.get('cancel_reason', 'Hủy từ nhân viên')
        order.status = 'cancelled'
        order.cancel_reason = cancel_reason
        order.save()
        
        messages.success(request, f'Đơn #{order.id} đã bị hủy. Lý do: {cancel_reason}')
        
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
    
    return redirect('kitchen')

def revenue_report_view(request):
    """Xem báo cáo doanh thu (US-10)"""
    # Chỉ manager/admin mới xem được
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xem báo cáo')
        return redirect('home')
    
    from apps.orders.reports import ReportService
    from datetime import datetime, timedelta
    
    # Lấy khoảng thời gian từ request
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        date_from = datetime.strptime(date_from, '%Y-%m-%d').date()
    else:
        date_from = datetime.now().date() - timedelta(days=30)
    
    if date_to:
        date_to = datetime.strptime(date_to, '%Y-%m-%d').date()
    else:
        date_to = datetime.now().date()
    
    # Lấy dữ liệu
    revenue_data = ReportService.get_revenue_by_date_range(date_from, date_to)
    daily_revenue = ReportService.get_daily_revenue(days=30)
    stats = ReportService.get_order_statistics()
    
    context = {
        'revenue_data': revenue_data,
        'daily_revenue': daily_revenue,
        'stats': stats,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'orders/reports/revenue_report.html', context)

def best_seller_report_view(request):
    """Xem báo cáo pizza bán chạy (US-11)"""
    # Chỉ manager/admin mới xem được
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xem báo cáo')
        return redirect('home')
    
    from apps.orders.reports import ReportService
    
    # Lấy số ngày từ request
    days_back = int(request.GET.get('days', 30))
    
    # Lấy top pizzas
    top_pizzas = ReportService.get_top_pizzas(limit=10, days_back=days_back)
    stats = ReportService.get_order_statistics()
    
    context = {
        'top_pizzas': top_pizzas,
        'days_back': days_back,
        'stats': stats,
    }
    
    return render(request, 'orders/reports/best_seller_report.html', context)