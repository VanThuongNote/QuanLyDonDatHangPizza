# apps/orders/reports.py - Report utilities

from django.db.models import Sum, Count, Q, Max
from django.utils import timezone
from datetime import timedelta
from .models import Order, OrderItem
from apps.products.models import Pizza

class ReportService:
    @staticmethod
    def get_revenue_time_stats(date_from=None, date_to=None, customer_id=None):
        """Doanh thu kỳ này, Tổng đơn, Trung bình"""
        completed_orders = Order.objects.filter(status='completed')
        
        if date_from:
            completed_orders = completed_orders.filter(created_at__date__gte=date_from)
        if date_to:
            completed_orders = completed_orders.filter(created_at__date__lte=date_to)
        if customer_id:
            completed_orders = completed_orders.filter(customer_id=customer_id)
            
        total_revenue = completed_orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
        total_orders = completed_orders.count()
        avg_value = total_revenue / total_orders if total_orders > 0 else 0

        # Nếu user muốn daily/monthly ta có thể lấy riêng cho hôm nay hoặc dựa trên khoảng được chọn.
        # Ở đây the UI có Doanh thu ngày / tháng, ta có thể tính:
        today = timezone.now().date()
        daily = Order.objects.filter(status='completed', created_at__date=today).aggregate(Sum('total_price'))['total_price__sum'] or 0
        start_of_month = today.replace(day=1)
        monthly = Order.objects.filter(status='completed', created_at__date__gte=start_of_month).aggregate(Sum('total_price'))['total_price__sum'] or 0

        return {
            'daily': daily,
            'monthly': monthly,
            'period_revenue': total_revenue, # Doanh thu trong khoảng thời gian được lọc
            'total_orders': total_orders,
            'avg_value': avg_value
        }

    @staticmethod
    def get_product_stats(date_from=None, date_to=None, customer_id=None):
        """Món bán chạy & Doanh thu theo từng danh mục món"""
        qs = OrderItem.objects.filter(order__status='completed')
        if date_from: qs = qs.filter(order__created_at__date__gte=date_from)
        if date_to: qs = qs.filter(order__created_at__date__lte=date_to)
        if customer_id: qs = qs.filter(order__customer_id=customer_id)

        # Món bán chạy nhất (Lấy 5 món)
        top_items = qs.values('product_type').annotate(
            total_sold=Sum('quantity'),
            revenue=Sum('price')
        ).order_by('-total_sold')

        # Thêm chi tiết cho pizza
        top_pizzas = qs.filter(product_type='pizza').values('pizza__name').annotate(
            total_sold=Sum('quantity'),
            revenue=Sum('price')
        ).order_by('-total_sold')[:5]

        return {
            'categories': top_items,
            'top_pizzas': list(top_pizzas)
        }

    @staticmethod
    def get_time_stats(date_from=None, date_to=None, customer_id=None):
        """Giờ cao điểm & Ngày bán tốt"""
        from django.db.models.functions import ExtractHour, ExtractWeekDay
        
        completed = Order.objects.filter(status='completed')
        if date_from: completed = completed.filter(created_at__date__gte=date_from)
        if date_to: completed = completed.filter(created_at__date__lte=date_to)
        if customer_id: completed = completed.filter(customer_id=customer_id)
        
        # Giờ cao điểm
        peak_hours = completed.annotate(hour=ExtractHour('created_at')).values('hour').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        # Ngày trong tuần bán tốt (1=Sunday, 2=Monday...)
        best_days = completed.annotate(day=ExtractWeekDay('created_at')).values('day').annotate(
            revenue=Sum('total_price')
        ).order_by('-revenue')[:5]

        # Ánh xạ index
        day_names = {1: 'Chủ nhật', 2: 'Thứ 2', 3: 'Thứ 3', 4: 'Thứ 4', 5: 'Thứ 5', 6: 'Thứ 6', 7: 'Thứ 7'}
        best_days_mapped = [{'day': day_names.get(d['day'], str(d['day'])), 'revenue': d['revenue']} for d in best_days]

        return {
            'peak_hours': list(peak_hours),
            'best_days': best_days_mapped
        }

    @staticmethod
    def get_order_status_stats(date_from=None, date_to=None, customer_id=None):
        """Số đơn thành công / Số đơn hủy"""
        qs = Order.objects.all()
        if date_from: qs = qs.filter(created_at__date__gte=date_from)
        if date_to: qs = qs.filter(created_at__date__lte=date_to)
        if customer_id: qs = qs.filter(customer_id=customer_id)
        success = qs.filter(status='completed').count()
        cancelled = qs.filter(status='cancelled').count()
        return {'success': success, 'cancelled': cancelled}

    @staticmethod
    def get_customer_stats(date_from=None, date_to=None):
        """Khách mới / Khách cũ (dựa trên các đơn hàng thành công trong kỳ)"""
        from apps.users.models import User
        # Count customers with completed orders
        orders_qs = Order.objects.filter(status='completed')
        if date_from: orders_qs = orders_qs.filter(created_at__date__gte=date_from)
        if date_to: orders_qs = orders_qs.filter(created_at__date__lte=date_to)
            
        # Lấy danh sách id khách hàng có order trong kỳ
        customer_ids_in_period = orders_qs.values_list('customer_id', flat=True).distinct()
        
        # Với những khách hàng này, kiểm tra tổng số đơn hàng
        customers_total = User.objects.filter(id__in=customer_ids_in_period).annotate(
            total_orders_ever=Count('orders', filter=Q(orders__status='completed'))
        )

        new_customers = customers_total.filter(total_orders_ever=1).count()
        returning_customers = customers_total.filter(total_orders_ever__gt=1).count()

        return {'new': new_customers, 'returning': returning_customers}

    @staticmethod
    def get_payment_stats(date_from=None, date_to=None, customer_id=None):
        """Thanh toán COD / Online"""
        from apps.payments.models import Payment
        qs = Payment.objects.filter(order__status='completed')
        if date_from: qs = qs.filter(created_at__date__gte=date_from)
        if date_to: qs = qs.filter(created_at__date__lte=date_to)
        if customer_id: qs = qs.filter(order__customer_id=customer_id)
        
        cod = qs.filter(method='cod').count()
        online = qs.filter(method__in=['vnpay', 'momo', 'bank_transfer', 'online']).count()
        
        return {'cod': cod, 'online': online}

    @staticmethod
    def get_discount_stats(date_from=None, date_to=None):
        """Tạm thời chưa có table/column lưu discount nên return 0"""
        total_discount = 0  # Khi nào DB cập nhật thêm trường discount thì thay
        return {'total_discount': total_discount}
        
    @staticmethod
    def get_revenue_by_date_range(start_date, end_date):
        """Lấy doanh thu trong khoảng thời gian (US-10)"""
        from datetime import datetime, time
        start_dt = timezone.make_aware(datetime.combine(start_date, time.min))
        end_dt = timezone.make_aware(datetime.combine(end_date, time.max))
        
        orders = Order.objects.filter(
            status__in=['confirmed', 'preparing', 'ready', 'shipping', 'completed'],  # Tính cả các đơn đang xử lý
            created_at__gte=start_dt,
            created_at__lte=end_dt
        )
        revenue = orders.aggregate(total=Sum('total_price'))['total'] or 0
        return {'revenue': revenue, 'order_count': orders.count(), 'start_date': start_date, 'end_date': end_date}
        
    @staticmethod
    def get_daily_revenue(days=7, date_from=None, date_to=None, customer_id=None):
        results = []
        base_qs = Order.objects.filter(status__in=['completed', 'shipping', 'preparing'])
        if customer_id: base_qs = base_qs.filter(customer_id=customer_id)
        
        if date_from and date_to:
            delta = (date_to - date_from).days
            for i in range(delta + 1):
                date = date_from + timedelta(days=i)
                daily_revenue = base_qs.filter(created_at__date=date).aggregate(Sum('total_price'))['total_price__sum'] or 0
                results.append({'date': date, 'revenue': daily_revenue, 'formatted_date': date.strftime('%d/%m')})
        else:
            for i in range(days, -1, -1):
                date = (timezone.now() - timedelta(days=i)).date()
                daily_revenue = base_qs.filter(created_at__date=date).aggregate(Sum('total_price'))['total_price__sum'] or 0
                results.append({'date': date, 'revenue': daily_revenue, 'formatted_date': date.strftime('%d/%m')})
        return results

    @staticmethod
    def get_customer_breakdown(date_from=None, date_to=None, search_query=None):
        """Lấy danh sách khách hàng và đóng góp của họ trong kỳ"""
        from apps.users.models import User
        orders_qs = Order.objects.filter(status='completed')
        if date_from: orders_qs = orders_qs.filter(created_at__date__gte=date_from)
        if date_to: orders_qs = orders_qs.filter(created_at__date__lte=date_to)
        
        # Nếu search_query có, ta lọc User trước rồi mới lọc đơn
        user_ids = None
        if search_query:
            user_ids = User.objects.filter(
                Q(username__icontains=search_query) | 
                Q(first_name__icontains=search_query) | 
                Q(last_name__icontains=search_query)
            ).values_list('id', flat=True)
            orders_qs = orders_qs.filter(customer_id__in=user_ids)

        customer_stats = orders_qs.values('customer_id').annotate(
            order_count=Count('id'),
            total_spent=Sum('total_price'),
            last_order=Max('created_at')
        ).order_by('-total_spent')
        
        results = []
        for stat in customer_stats:
            try:
                user = User.objects.get(id=stat['customer_id'])
                results.append({
                    'customer': user,
                    'order_count': stat['order_count'],
                    'total_spent': stat['total_spent'],
                    'last_order': stat['last_order']
                })
            except User.DoesNotExist:
                continue
        return results

    @staticmethod
    def get_order_statistics():
        stats = Order.objects.aggregate(
            total_orders=Count('id'),
            completed_orders=Count('id', filter=Q(status='completed')),
            pending_orders=Count('id', filter=Q(status='pending')),
            cancelled_orders=Count('id', filter=Q(status='cancelled')),
            total_revenue=Sum('total_price', filter=Q(status__in=['completed', 'shipping', 'preparing']))
        )
        stats['total_revenue'] = stats['total_revenue'] or 0
        stats['average_order_value'] = (stats['total_revenue'] / stats['completed_orders'] if stats['completed_orders'] > 0 else 0)
        return stats

    @staticmethod
    def get_top_pizzas(limit=10, days_back=30):
        """Lấy pizza bán chạy nhất (US-11)"""
        start_date = timezone.now() - timedelta(days=days_back)
        
        # Aggregate pizza sales
        pizza_sales = OrderItem.objects.filter(
            order__status__in=['confirmed', 'preparing', 'ready', 'shipping', 'completed'],
            order__created_at__gte=start_date,
            product_type='pizza'
        ).values('pizza').annotate(
            total_quantity=Count('id'),
            total_sold=Sum('quantity'),
            total_revenue=Sum('price')
        ).order_by('-total_sold')[:limit]
        
        # Get pizza details
        results = []
        for sale in pizza_sales:
            try:
                # If sale['pizza'] is None (deleted product), skip
                if not sale['pizza']: continue
                pizza = Pizza.objects.get(id=sale['pizza'])
                results.append({
                    'pizza': pizza,
                    'quantity': sale['total_sold'],
                    'times_ordered': sale['total_quantity'],
                    'revenue': sale['total_revenue']
                })
            except Pizza.DoesNotExist:
                pass
        
        return results

    @staticmethod
    def get_daily_revenue(days=7):
        """Thống kê doanh thu theo từng ngày trong một khoảng thời gian (phục vụ vẽ biểu đồ)"""
        from datetime import datetime, time
        results = []
        
        for i in range(days, -1, -1):
            day_date = (timezone.now() - timedelta(days=i)).date()
            start_dt = timezone.make_aware(datetime.combine(day_date, time.min))
            end_dt = timezone.make_aware(datetime.combine(day_date, time.max))
            
            daily_revenue = Order.objects.filter(
                status__in=['confirmed', 'preparing', 'ready', 'shipping', 'completed'],
                created_at__gte=start_dt,
                created_at__lte=end_dt
            ).aggregate(Sum('total_price'))['total_price__sum'] or 0
            
            results.append({
                'date': day_date,
                'revenue': daily_revenue,
                'formatted_date': day_date.strftime('%d/%m')
            })
        
        return results

    @staticmethod
    def get_revenue_by_month(year, month):
        """Tính toán tổng doanh thu thu được trong một tháng cụ thể của một năm nhất định"""
        from datetime import date
        import calendar
        
        # Lấy ngày đầu và cuối tháng
        first_day = date(year, month, 1)
        last_day = date(year, month, calendar.monthrange(year, month)[1])
        
        return ReportService.get_revenue_by_date_range(first_day, last_day)