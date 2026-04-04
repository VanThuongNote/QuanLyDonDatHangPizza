from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.core.paginator import Paginator
from .models import Order, OrderItem, Notification
from apps.products.models import Pizza, Topping, Drink, SideDish
from apps.payments.models import Payment
from .services.cart_service import CartService
from .services.notification_service import NotificationService

class OrderService:
    @staticmethod
    def create_order(customer, items_data, total_price):
        """Khởi tạo một đơn hàng mới cho khách hàng (US-03)"""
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
        """Thay đổi trạng thái của đơn hàng hiện có (US-08, US-09)"""
        order = Order.objects.get(id=order_id)
        old_status = order.status
        order.status = status
        if cancel_reason:
            order.cancel_reason = cancel_reason
        order.save()
        
        # Send notifications based on status change
        if status == 'confirmed':
            # Nhân viên xác nhận -> thông báo cho khách, bếp, shipper, quản lý
            NotificationService.send_notification(
                order=order,
                notification_type='order_confirmed',
                notify_roles=['customer', 'kitchen', 'delivery', 'service', 'manager']
            )
        elif status == 'preparing':
            # Bếp bắt đầu chế biến -> thông báo cho khách, shipper
            NotificationService.send_notification(
                order=order,
                notification_type='order_preparing',
                notify_roles=['customer', 'delivery']
            )
        elif status == 'ready':
            # Bếp hoàn tất -> thông báo cho khách, shipper, phục vụ
            NotificationService.send_notification(
                order=order,
                notification_type='order_ready',
                notify_roles=['customer', 'delivery', 'service']
            )
        elif status == 'shipping':
            # Shipper lấy hàng -> thông báo cho khách, phục vụ
            NotificationService.send_notification(
                order=order,
                notification_type='order_shipping',
                notify_roles=['customer', 'service']
            )
        elif status == 'completed':
            # Giao xong -> thông báo cho khách, shipper, phục vụ, quản lý
            NotificationService.send_notification(
                order=order,
                notification_type='order_completed',
                notify_roles=['customer', 'delivery', 'service', 'manager']
            )
        elif status == 'cancelled':
            # Hủy đơn -> thông báo cho khách, bếp, phục vụ, shipper, quản lý
            NotificationService.send_notification(
                order=order,
                notification_type='order_cancelled',
                notify_roles=['customer', 'kitchen', 'delivery', 'service', 'manager']
            )
        
        return order

    @staticmethod
    def get_customer_orders(customer):
        """Lấy danh sách tất cả các đơn hàng thuộc về một khách hàng cụ thể"""
        return Order.objects.filter(customer=customer).prefetch_related('items').order_by('-created_at')

def cart_view(request):
    """Hiển thị nội dung giỏ hàng hiện tại cùng với tổng tiền"""
    cart = request.session.get("cart", [])
    cart_details = CartService.get_cart_details(cart)
    
    context = {
        "cart_items": cart_details["items"],
        "total": cart_details["total"]
    }

    return render(request, "orders/cart.html", context)

def order_history_view(request):
    """Xem lịch sử đơn hàng của khách (có lọc trạng thái, tìm kiếm, phân trang) (US-06)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '').strip()
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    customer_filter = request.GET.get('customer', '').strip()  # For staff: filter by customer
    page = request.GET.get('page', 1)
    
    # Check if user is staff (can view all orders) or customer (can only view their own)
    is_staff = request.user.role in ['service', 'kitchen', 'delivery', 'manager'] or request.user.is_superuser
    
    if is_staff:
        # Staff can view all orders
        orders = Order.objects.all().prefetch_related('items').order_by('-created_at')
    else:
        # Customers can only view their own orders
        orders = OrderService.get_customer_orders(request.user).order_by('-created_at')
    
    # Apply status filter
    if status_filter == 'pending':
        orders = orders.filter(status='pending')
    elif status_filter == 'processing':
        orders = orders.filter(status__in=['confirmed', 'preparing', 'ready', 'shipping'])
    elif status_filter == 'completed':
        orders = orders.filter(status='completed')
    elif status_filter == 'cancelled':
        orders = orders.filter(status='cancelled')
    
    # Apply search query (search by order ID)
    # Apply search query (Improved: AND matching for ID, name, email, phone)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            orders = orders.filter(
                Q(id__icontains=term) | 
                Q(full_name__icontains=term) | 
                Q(phone__icontains=term) | 
                Q(address__icontains=term) | 
                Q(customer__username__icontains=term) | 
                Q(customer__first_name__icontains=term) | 
                Q(customer__last_name__icontains=term) |
                Q(customer__phone__icontains=term) |
                Q(customer__email__icontains=term)
            )
    
    # Apply customer filter (for staff only)
    if customer_filter and is_staff:
        orders = orders.filter(Q(customer__username__icontains=customer_filter) | Q(customer__email__icontains=customer_filter))
    
    # Apply date range filter
    if date_from:
        try:
            from datetime import datetime
            date_from_obj = datetime.fromisoformat(date_from)
            orders = orders.filter(created_at__gte=date_from_obj)
        except ValueError:
            pass
    
    if date_to:
        try:
            from datetime import datetime
            date_to_obj = datetime.fromisoformat(date_to)
            orders = orders.filter(created_at__lte=date_to_obj)
        except ValueError:
            pass
    
    # Pagination - 5 items per page
    paginator = Paginator(orders, 5)
    page_obj = paginator.get_page(page)
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    return render(request, 'orders/history.html', {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'current_status': status_filter,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'customer_filter': customer_filter,
        'is_staff': is_staff,
        'extra_params': extra_params,
    })

def order_detail_view(request, order_id):
    """Xem chi tiết đơn hàng (US-06 Enhancement)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Chỉ xem được đơn của mình hoặc nếu là staff
    order = get_object_or_404(Order, id=order_id)
    
    is_employee = request.user.role in ['service', 'kitchen', 'delivery', 'manager'] or request.user.is_superuser
    if order.customer != request.user and not is_employee:
        messages.error(request, "Bạn không có quyền xem đơn hàng này!")
        return redirect('order_history')
    
    order_items = OrderItem.objects.filter(order=order)
    
    context = {
        'order': order,
        'order_items': order_items
    }
    return render(request, 'orders/order_detail.html', context)

def kitchen_view(request):
    """Giao diện dành cho nhân viên bếp: Chỉ xem đơn đã xác nhận và đang làm"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.role == 'kitchen' or request.user.is_superuser or request.user.role == 'manager'):
        messages.error(request, 'Bạn không có quyền truy cập bếp')
        return redirect('home')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'confirmed')  # Default show confirmed orders
    page = request.GET.get('page', 1)
    
    orders = Order.objects.filter(status__in=['confirmed', 'preparing']).prefetch_related('items')
    
    # Apply status filter
    if status_filter == 'confirmed':
        orders = orders.filter(status='confirmed')
    elif status_filter == 'preparing':
        orders = orders.filter(status='preparing')
    
    # Apply search query (Improved: AND matching for ID, name, email, phone)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            orders = orders.filter(
                Q(id__icontains=term) | 
                Q(full_name__icontains=term) | 
                Q(phone__icontains=term) | 
                Q(address__icontains=term) | 
                Q(customer__username__icontains=term) | 
                Q(customer__first_name__icontains=term) | 
                Q(customer__last_name__icontains=term) |
                Q(customer__phone__icontains=term) |
                Q(customer__email__icontains=term)
            )
    
    # Pagination - 5 items per page
    paginator = Paginator(orders.order_by('-created_at'), 5)
    page_obj = paginator.get_page(page)
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'search_query': search_query,
        'current_status': status_filter,
        'extra_params': extra_params,
    }
    return render(request, 'orders/kitchen.html', context)

def service_dashboard(request):
    """Giao diện dành cho nhân viên phục vụ: Tiếp nhận đơn và hoàn tất giao hàng"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.role == 'service' or request.user.is_superuser or request.user.role == 'manager'):
        messages.error(request, 'Bạn không có quyền truy cập panel phục vụ')
        return redirect('home')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'pending')  # Default show pending orders
    page = request.GET.get('page', 1)
    
    # Phục vụ xem đơn mới (chưa xác nhận) và đơn bếp đã làm xong (sẵn sàng)
    orders = Order.objects.filter(status__in=['pending', 'ready', 'shipping', 'completed']).prefetch_related('items')
    
    # Apply status filter
    if status_filter == 'pending':
        orders = orders.filter(status='pending')
    elif status_filter == 'ready':
        orders = orders.filter(status='ready')
    elif status_filter == 'shipping':
        orders = orders.filter(status='shipping')
    elif status_filter == 'completed':
        orders = orders.filter(status='completed')
    
    # Apply search query (Improved: AND matching for ID, name, email, phone)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            orders = orders.filter(
                Q(id__icontains=term) | 
                Q(full_name__icontains=term) | 
                Q(phone__icontains=term) | 
                Q(address__icontains=term) | 
                Q(customer__username__icontains=term) | 
                Q(customer__first_name__icontains=term) | 
                Q(customer__last_name__icontains=term) |
                Q(customer__phone__icontains=term) |
                Q(customer__email__icontains=term)
            )
    
    # Pagination - 5 items per page
    paginator = Paginator(orders.order_by('-created_at'), 5)
    page_obj = paginator.get_page(page)
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'search_query': search_query,
        'current_status': status_filter,
        'extra_params': extra_params,
    }
    return render(request, 'orders/service_dashboard.html', context)

def pizza_detail(request, pizza_id):
    """Hiển thị thông tin chi tiết của một loại pizza để khách hàng tùy chỉnh (size, topping)"""
    pizza = get_object_or_404(Pizza, id=pizza_id)
    toppings = Topping.objects.all()
    
    # Handle edit mode
    edit_index = request.GET.get('edit_index')
    item_data = None
    if edit_index is not None:
        cart = request.session.get('cart', [])
        idx = int(edit_index)
        if 0 <= idx < len(cart):
            item_data = cart[idx]
            
    return render(request, 'products/pizza_detail.html', {
        'pizza': pizza,
        'toppings': toppings,
        'edit_index': edit_index,
        'item_data': item_data
    })

def edit_cart_item(request, index):
    """Điều hướng người dùng đến trang chỉnh sửa sản phẩm tương ứng"""
    cart = request.session.get('cart', [])
    if 0 <= index < len(cart):
        item = cart[index]
        product_type = item.get('product_type', 'pizza')
        
        if product_type == 'pizza':
            return redirect(f"/orders/pizza/{item['pizza_id']}/?edit_index={index}")
            
    return redirect('cart')

def add_to_cart(request):
    if request.method == "POST":
        product_type = request.POST.get("product_type", "pizza")
        cart = request.session.get("cart", [])
        
        product_data = {
            "product_type": product_type,
            "quantity": int(request.POST.get("quantity", 1))
        }
        
        if product_type == "pizza":
            product_data.update({
                "pizza_id": request.POST.get("pizza_id"),
                "size": request.POST.get("size", "M"),
                "toppings": request.POST.getlist("toppings")
            })
            success_msg = "🍕 Đã thêm pizza vào giỏ hàng!"
        elif product_type == "drink":
            product_data["drink_id"] = request.POST.get("drink_id")
            success_msg = "🥤 Đã thêm nước uống vào giỏ hàng!"
        elif product_type == "side_dish":
            product_data["side_dish_id"] = request.POST.get("side_dish_id")
            success_msg = "🍟 Đã thêm món khác vào giỏ hàng!"
            
        edit_index = request.POST.get("edit_index")
        if edit_index is not None:
            edit_index = int(edit_index)
            request.session["cart"] = CartService.update_cart_item(cart, edit_index, product_data)
            success_msg = f"✅ Đã cập nhật {product_type} trong giỏ hàng!"
        else:
            request.session["cart"] = CartService.add_to_cart(cart, product_data)
            success_msg = success_msg # already set above
            
        messages.success(request, success_msg)
        
        return redirect("cart")

def payment_view(request):
    """Hiển thị trang thanh toán với tóm tắt đơn hàng"""
    if not request.user.is_authenticated:
        messages.error(request, 'Bạn cần đăng nhập để thanh toán')
        return redirect('login')
    
    cart = request.session.get("cart", [])
    if not cart:
        messages.error(request, 'Giỏ hàng của bạn trống')
        return redirect('cart')

    cart_details = CartService.get_cart_details(cart)
    
    context = {
        "cart_items": cart_details["items"],
        "total": cart_details["total"],
        "default_name": f"{request.user.first_name}",
        "default_phone": f"{request.user.phone or ''}",
        "default_address": f"{request.user.address or ''}"
    }

    return render(request, 'payments/payment.html', context)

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
    delivery_method = request.POST.get('delivery_method', 'delivery')
    
    # Validate
    if not full_name or not phone:
        messages.error(request, 'Vui lòng điền đầy đủ thông tin liên hệ')
        return redirect('payment')
    
    if delivery_method == 'delivery' and not address:
        messages.error(request, 'Vui lòng cung cấp địa chỉ giao hàng')
        return redirect('payment')
    
    # Lấy giỏ hàng từ session
    cart = request.session.get('cart', [])
    
    if not cart:
        messages.error(request, 'Giỏ hàng của bạn trống')
        return redirect('cart')
    
    # Lấy giỏ hàng chi tiết từ Service
    cart_details = CartService.get_cart_details(cart)
    total_price = cart_details["total"]
    
    if total_price <= 0:
        messages.error(request, 'Lỗi tính toán giá')
        return redirect('cart')
    
    # Tạo đơn hàng
    order = Order.objects.create(
        customer=request.user,
        total_price=total_price,
        status='pending',
        full_name=full_name,
        phone=phone,
        address=address if delivery_method == 'delivery' else 'Nhận tại quán',
        delivery_method=delivery_method
    )
    
    # Thêm các items vào order
    for item in cart_details["items"]:
        product_type = item['product_type']
        
        order_item = OrderItem.objects.create(
            order=order,
            product_type=product_type,
            quantity=item['quantity'],
            price=item['price'],
            size=item.get('size')
        )
        
        if product_type == 'pizza':
            order_item.pizza = item['product']
            index = item['index']
            original_item = cart[index]
            topping_codes = original_item.get('toppings', [])
            toppings_list = Topping.objects.filter(code__in=topping_codes)
            order_item.toppings.set(toppings_list)
        elif product_type == 'drink':
            order_item.drink = item['product']
        elif product_type == 'side_dish':
            order_item.side_dish = item['product']
            
        order_item.save()
    
    # Tạo payment record
    try:
        import datetime
        transaction_id = f"TXN{order.id:06d}{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        is_paid = False
        
        Payment.objects.create(
            order=order,
            method=payment_method,
            amount=total_price,
            transaction_id=transaction_id,
            is_paid=is_paid
        )
        
        # Đơn chuyển khoản hiển thị QR sau khi tạo đơn -> status ban đầu vẫn là pending (chờ admin check tiền).
    except Exception as e:
        messages.warning(request, f'Cảnh báo: Không tạo được record thanh toán ({str(e)})')

    # Send notification: order placed (notify customer, staff, kitchen, delivery, manager)
    try:
        NotificationService.send_notification(
            order=order,
            notification_type='order_placed',
            notify_roles=['customer', 'service', 'kitchen', 'delivery', 'manager']
        )
    except Exception:
        pass
    
    request.session['cart'] = []
    return redirect('payment_success', order_id=order.id)

def payment_success_view(request, order_id):
    """Trang xác nhận thanh toán thành công"""
    try:
        order = Order.objects.get(id=order_id, customer=request.user)
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
        return redirect('home')
    
    payment = getattr(order, 'payment', None)
    items = order.items.all()
    
    context = {
        'order': order,
        'payment': payment,
        'items': items
    }
    return render(request, 'payments/payment_success.html', context)

def remove_from_cart(request, index):
    """Loại bỏ một mặt hàng khỏi giỏ hàng"""
    cart = request.session.get("cart", [])
    if index < len(cart):
        cart.pop(index)
    request.session["cart"] = cart
    return redirect("cart")

def home_view(request):
    """Trang chủ hiển thị các sản phẩm đề xuất"""
    from apps.products.models import Pizza, Topping, SideDish, Drink, Size
    recommended_pizzas = Pizza.objects.filter(is_available=True)[:4]
    recommended_drinks = Drink.objects.filter(is_available=True)[:4]
    recommended_sides = SideDish.objects.filter(is_available=True)[:4]
    all_toppings = Topping.objects.filter(is_available=True)
    all_sizes = Size.objects.all()
    
    return render(request, 'home.html', {
        'recommended_pizzas': recommended_pizzas,
        'recommended_drinks': recommended_drinks,
        'recommended_sides': recommended_sides,
        'all_toppings': all_toppings,
        'all_sizes': all_sizes
    })

def update_order_status(request, order_id, new_status):
    """Cập nhật trạng thái đơn hàng dựa trên vai trò (Bếp vs Phục vụ vs Giao hàng)"""
    if request.method != 'POST':
        return redirect('home')
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    try:
        order = Order.objects.get(id=order_id)
        old_status = order.status
        user_role = request.user.role
        redirect_to = 'home'
        
        # Logic phân quyền trạng thái
        if user_role == 'kitchen':
            if (old_status == 'confirmed' and new_status == 'preparing') or \
               (old_status == 'preparing' and new_status == 'ready'):
                redirect_to = 'kitchen'
            else:
                messages.error(request, 'Bếp không có quyền chuyển trạng thái này')
                return redirect('kitchen')
            
        elif user_role == 'service':
            if (old_status == 'pending' and new_status == 'confirmed') or \
               (old_status == 'ready' and new_status == 'completed' and order.delivery_method != 'delivery') or \
               (old_status == 'ready' and new_status == 'shipping' and order.delivery_method == 'delivery') or \
               (old_status == 'shipping' and new_status == 'completed'):
                redirect_to = 'service_dashboard'
            else:
                messages.error(request, f'Phục vụ không có quyền chuyển từ {old_status} sang {new_status}')
                return redirect('service_dashboard')
        
        elif user_role == 'delivery':
            # Giao hàng có thể chuyển từ ready -> shipping, hoặc shipping -> completed
            # Hoặc báo giao thất bại (chuyển sang cancelled)
            if old_status == 'ready' and new_status == 'shipping' and order.delivery_staff == request.user:
                redirect_to = 'delivery_dashboard'
            elif old_status == 'shipping' and new_status == 'completed' and order.delivery_staff == request.user:
                redirect_to = 'delivery_dashboard'
            elif old_status in ['ready', 'shipping'] and new_status == 'cancelled' and order.delivery_staff == request.user:
                order.cancel_reason = request.POST.get('cancel_reason', 'Giao hàng thất bại')
                redirect_to = 'delivery_dashboard'
            else:
                messages.error(request, 'Bạn thao tác sai hoặc không đúng quy trình trạng thái')
                return redirect('delivery_dashboard')

        elif request.user.is_superuser or user_role == 'manager':
            redirect_to = 'kitchen' # Mặc định admin về kitchen hoặc service tùy thích
        else:
            messages.error(request, 'Bạn không có quyền thực hiện')
            return redirect('home')

        # Cập nhật qua OrderService để đảm bảo notifications được gửi
        try:
            order = OrderService.update_order_status(order.id, new_status)

            # Đối soát thanh toán khi hoàn tất
            if new_status == 'completed' and hasattr(order, 'payment'):
                order.payment.is_paid = True
                order.payment.save()

            messages.success(request, f'Đã cập nhật đơn #{order.id} thành công')
            return redirect(redirect_to)
        except Exception as e:
            messages.error(request, f'Lỗi khi cập nhật trạng thái: {str(e)}')
            return redirect(redirect_to)
        
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
    
    return redirect('home')

def check_new_orders(request):
    """API để kiểm tra số lượng đơn hàng mới (polling)"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
        
    auth_roles = ['kitchen', 'service', 'manager']
    if not (request.user.role in auth_roles or request.user.is_superuser):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    
    last_count = int(request.GET.get('last_count', 0))
    current_count = Order.objects.filter(status='pending').count()
    
    return JsonResponse({
        'has_new': current_count > last_count,
        'current_count': current_count
    })

def check_delivery_updates(request):
    """API cho shipper kiểm tra đơn hàng mới có sẵn"""
    if not request.user.is_authenticated or request.user.role not in ['delivery', 'manager', 'admin']:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
        
    last_count = int(request.GET.get('last_count', 0))
    current_count = Order.objects.filter(
        delivery_method='delivery',
        status__in=['confirmed', 'preparing', 'ready', 'shipping'],
        delivery_staff__isnull=True
    ).count()
    
    return JsonResponse({
        'has_new': current_count > last_count,
        'current_count': current_count
    })

def check_order_status(request, order_id):
    """API cho khách hàng kiểm tra thay đổi trạng thái đơn hàng"""
    try:
        order = Order.objects.get(id=order_id)
        # Chỉ khách hàng của đơn đó hoặc nhân viên mới được xem
        if order.customer != request.user and not request.user.is_staff:
            return JsonResponse({'error': 'Forbidden'}, status=403)
            
        return JsonResponse({
            'status': order.status,
            'status_display': order.get_status_display()
        })
    except Order.DoesNotExist:
        return JsonResponse({'error': 'Not Found'}, status=404)

def cancel_order(request, order_id):
    """Hủy đơn hàng (Nhân viên hoặc Khách hàng mơi đặt)"""
    if request.method != 'POST':
        return redirect('home')
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    try:
        order = Order.objects.get(id=order_id)
        is_customer = (request.user == order.customer)
        is_staff = (request.user.role in ['service', 'kitchen', 'manager'] or request.user.is_superuser)
        
        if not (is_staff or is_customer):
            messages.error(request, 'Bạn không có quyền hủy đơn hàng này')
            return redirect('home')
        
        # Staff can cancel pending, confirmed, preparing orders
        # Customers can only cancel pending orders
        allowed_statuses = ['pending', 'confirmed', 'preparing'] if is_staff else ['pending']
        
        if order.status not in allowed_statuses:
            messages.warning(request, 'Đơn hàng đã được xử lý, không thể hủy.')
            if is_customer:
                return redirect('order_detail', order_id=order.id)
            if request.user.role == 'kitchen':
                return redirect('kitchen')
            return redirect('service_dashboard')
        
        cancel_reason = request.POST.get('cancel_reason', 'Khách hàng tự hủy' if is_customer else 'Hủy từ nhân viên')
        
        # Use OrderService to handle notifications
        order.status = 'cancelled'
        order.cancel_reason = cancel_reason
        order.save()
        
        # Send cancel notification
        try:
            NotificationService.send_notification(
                order=order,
                notification_type='order_cancelled',
                notify_roles=['customer', 'kitchen', 'service']
            )
        except Exception:
            pass
        
        messages.success(request, f'Đơn #{order.id} đã bị hủy.')
        
        if is_customer:
            return redirect('order_history')
        if request.user.role == 'kitchen':
            return redirect('kitchen')
    except Order.DoesNotExist:
        messages.error(request, 'Không tìm thấy đơn hàng')
    
    return redirect('service_dashboard')

def revenue_report_view(request):
    """Xem báo cáo doanh thu với các chỉ số thống kê chi tiết"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xem báo cáo')
        return redirect('home')
    
    from apps.orders.reports import ReportService
    from apps.users.models import User
    from datetime import datetime, timedelta
    import calendar
    
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    preset = request.GET.get('preset')
    customer_id = request.GET.get('customer_id')
    
    today = datetime.now().date()
    
    if preset == 'week':
        # Tuần này (Bắt đầu từ Thứ 2)
        date_from = today - timedelta(days=today.weekday())
        date_to = today
    elif preset == 'month':
        # Tháng này
        date_from = today.replace(day=1)
        date_to = today
    elif preset == 'quarter':
        # Quý này
        quarter_month = ((today.month - 1) // 3) * 3 + 1
        date_from = today.replace(month=quarter_month, day=1)
        date_to = today
    elif preset == 'year':
        # Năm nay
        date_from = today.replace(month=1, day=1)
        date_to = today
    else:
        # Xử lý date_from/date_to thủ công
        if date_from: 
            try: date_from = datetime.strptime(date_from, '%Y-%m-%d').date()
            except: date_from = today.replace(day=1)
        else: 
            date_from = today.replace(day=1)
        
        if date_to: 
            try: date_to = datetime.strptime(date_to, '%Y-%m-%d').date()
            except: date_to = today
        else: 
            date_to = today

    # 1. Doanh thu
    revenue_stats = ReportService.get_revenue_time_stats(date_from, date_to, customer_id)
    
    # 2. Sản phẩm
    product_stats = ReportService.get_product_stats(date_from, date_to, customer_id)
    
    # 3. Thời gian
    time_stats = ReportService.get_time_stats(date_from, date_to, customer_id)
    
    # 4. Đơn hàng
    order_stats = ReportService.get_order_status_stats(date_from, date_to, customer_id)
    
    # 5. Khách hàng
    customer_stats = ReportService.get_customer_stats(date_from, date_to) # Stats tổng quát không lọc theo 1 khách cụ thể
    
    # 6. Thanh toán
    payment_stats = ReportService.get_payment_stats(date_from, date_to, customer_id)
    
    # 7. Giảm giá
    discount_stats = ReportService.get_discount_stats(date_from, date_to)
    
    # Danh sách khách hàng và đóng góp của họ
    customer_list = ReportService.get_customer_breakdown(date_from, date_to)
    
    # Toàn bộ khách hàng cho dropdown filter
    all_customers = User.objects.filter(role='customer').only('id', 'first_name', 'username')
    
    context = {
        'revenue_stats': revenue_stats,
        'product_stats': product_stats,
        'time_stats': time_stats,
        'order_stats': order_stats,
        'customer_stats': customer_stats,
        'payment_stats': payment_stats,
        'discount_stats': discount_stats,
        'customer_list': customer_list,
        'all_customers': all_customers,
        
        'daily_revenue': ReportService.get_daily_revenue(days=(date_to - date_from).days, date_from=date_from, date_to=date_to, customer_id=customer_id),
        'date_from': date_from,
        'date_to': date_to,
        'current_preset': preset,
        'selected_customer_id': customer_id,
    }
    return render(request, 'orders/reports/revenue_report.html', context)

def best_seller_report_view(request):
    """Xem báo cáo pizza bán chạy"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xem báo cáo')
        return redirect('home')
    
    from apps.orders.reports import ReportService
    days_back = int(request.GET.get('days', 30))
    top_pizzas = ReportService.get_top_pizzas(limit=100, days_back=days_back)
    
    # Pagination - 5 items per page
    paginator = Paginator(top_pizzas, 5)
    page_obj = paginator.get_page(request.GET.get('page', 1))
    
    # Calculate extra GET params
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'top_pizzas': page_obj.object_list,
        'page_obj': page_obj,
        'days_back': days_back,
        'stats': ReportService.get_order_statistics(),
        'extra_params': extra_params,
    }
    return render(request, 'orders/reports/best_seller_report.html', context)

@login_required
def mark_as_paid(request, order_id):
    """Đánh dấu đơn hàng đã thanh toán"""
    if not (request.user.role in ['service', 'manager']):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
    
    order = get_object_or_404(Order, id=order_id)
    try:
        payment = order.payment
        payment.is_paid = True
        payment.save()
        messages.success(request, f'✅ Đơn hàng #{order.id} đã được đánh dấu là Đã thanh toán!')
    except Exception as e:
        messages.error(request, f'Lỗi khi cập nhật thanh toán: {str(e)}')
    return redirect('service_dashboard')

@login_required
def delivery_dashboard(request):
    """Trang dành cho nhân viên giao hàng"""
    if not (request.user.role == 'delivery' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền truy cập trang này')
        return redirect('home')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'ready')  # Default show ready orders
    page = request.GET.get('page', 1)
    
    # Đơn hàng có sẵn (Đã xác nhận HOẶC Đang làm HOẶC Sẵn sàng HOẶC Đang giao nhưng chưa ai nhận)
    # HOẶC Đơn hàng của user này ở bất kỳ trạng thái nào chưa hoàn tất
    orders = Order.objects.filter(
        delivery_method='delivery'
    ).filter(
        Q(status__in=['confirmed', 'preparing', 'ready', 'shipping'], delivery_staff__isnull=True) | 
        Q(status__in=['confirmed', 'preparing', 'ready', 'shipping'], delivery_staff=request.user)
    ).prefetch_related('items')
    
    # Apply status filter
    if status_filter == 'ready':
        orders = orders.filter(status__in=['confirmed', 'preparing', 'ready'])
    elif status_filter == 'shipping':
        orders = orders.filter(status='shipping')
    elif status_filter == 'completed':
        orders = orders.filter(status='completed')
    
    # Apply search query (Improved: AND matching for ID, name, email, phone)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            orders = orders.filter(
                Q(id__icontains=term) | 
                Q(full_name__icontains=term) | 
                Q(phone__icontains=term) | 
                Q(address__icontains=term) | 
                Q(customer__username__icontains=term) | 
                Q(customer__first_name__icontains=term) | 
                Q(customer__last_name__icontains=term) |
                Q(customer__phone__icontains=term) |
                Q(customer__email__icontains=term)
            )
    
    # Pagination - 5 items per page
    paginator = Paginator(orders.order_by('-created_at'), 5)
    page_obj = paginator.get_page(page)
    
    # Thống kê hôm nay
    today = timezone.now().date()
    delivered_today_qs = Order.objects.filter(
        delivery_staff=request.user,
        status='completed',
        updated_at__date=today
    ).order_by('-updated_at')
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'search_query': search_query,
        'current_status': status_filter,
        'total_delivered': delivered_today_qs.count(),
        'delivered_today': delivered_today_qs[:10],
        'extra_params': extra_params,
    }
    
    return render(request, 'orders/delivery_dashboard.html', context)

@login_required
def accept_delivery(request, order_id):
    """Nhân viên nhận đơn để đi giao"""
    if not (request.user.role == 'delivery' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
        
    # Cho phép nhận đơn từ lúc confirmed, preparing, ready, hoặc shipping (chưa ai nhận)
    order = get_object_or_404(Order, id=order_id, status__in=['confirmed', 'preparing', 'ready', 'shipping'], delivery_staff__isnull=True)
    order.delivery_staff = request.user
    order.save()
    # Notify customer and delivery role about acceptance
    try:
        NotificationService.send_notification(
            order=order,
            notification_type='order_shipping',
            notify_roles=['customer', 'delivery']
        )
    except Exception:
        pass

    messages.success(request, f'🚚 Bạn đã nhận đơn #{order.id}.')
    return redirect('delivery_dashboard')


@login_required
def notifications_api(request):
    """API returns unread count and recent notifications for current user"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    unread = NotificationService.get_unread_count(request.user)
    notifs = NotificationService.get_user_notifications(request.user, limit=10)
    data = {
        'unread_count': unread,
        'notifications': [
            {
                'id': n.id,
                'message': n.message,
                'is_read': n.is_read,
                'created_at': n.created_at.isoformat(),
                'order_id': n.order.id if n.order else None,
                'type': n.notification_type,
            } for n in notifs
        ]
    }
    return JsonResponse(data)


@login_required
def mark_notification_read(request, notification_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method Not Allowed'}, status=405)

    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        return JsonResponse({'ok': True})
    except Notification.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)


@login_required
def clear_all_notifications(request):
    """Xóa tất cả thông báo của người dùng hiện tại"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method Not Allowed'}, status=405)
    
    deleted_count, _ = Notification.objects.filter(user=request.user).delete()
    return JsonResponse({'ok': True, 'deleted': deleted_count})


@login_required
def mark_all_notifications_read(request):
    """Đánh dấu tất cả thông báo là đã đọc"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method Not Allowed'}, status=405)
    
    updated = Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'ok': True, 'updated': updated})

def reorder_view(request, order_id):
    """Mua lại đơn hàng cũ"""
    if not request.user.is_authenticated:
        return redirect('login')
        
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    cart = request.session.get("cart", [])
    
    unavailable_items = False
    added_count = 0
    
    for item in order.items.all():
        is_available = True
        product_data = {
            "product_type": item.product_type,
            "quantity": item.quantity
        }
        
        if item.product_type == 'pizza' and item.pizza:
            if not item.pizza.is_available:
                is_available = False
            else:
                product_data.update({
                    "pizza_id": str(item.pizza.id),
                    "size": item.size,
                    "toppings": [str(t.code) for t in item.toppings.filter(is_available=True)]
                })
        elif item.product_type == 'drink' and item.drink:
            if not item.drink.is_available:
                is_available = False
            else:
                product_data["drink_id"] = str(item.drink.id)
        elif item.product_type == 'side_dish' and item.side_dish:
            if not item.side_dish.is_available:
                is_available = False
            else:
                product_data["side_dish_id"] = str(item.side_dish.id)
        else:
            is_available = False
            
        if is_available:
            cart = CartService.add_to_cart(cart, product_data)
            added_count += 1
        else:
            unavailable_items = True

    request.session["cart"] = cart
    
    if added_count == 0:
        messages.error(request, "Tất cả các món trong đơn này đã ngừng kinh doanh.")
    elif unavailable_items:
        messages.warning(request, "Vài món trong đơn cũ đã hết hàng nên bị bỏ qua.")
    else:
        messages.success(request, f"Đã thêm các món từ đơn #{order.id} vào giỏ hàng.")
        
    return redirect('cart')