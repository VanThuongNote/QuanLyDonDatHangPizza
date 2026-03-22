# apps/orders/reports.py - Report utilities

from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Order, OrderItem
from apps.products.models import Pizza

class ReportService:
    
    @staticmethod
    def get_revenue_by_date_range(start_date, end_date):
        """Lấy doanh thu trong khoảng thời gian (US-10)"""
        orders = Order.objects.filter(
            status__in=['completed', 'shipping', 'preparing'],  # Không tính đơn hủy
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        )
        
        revenue = orders.aggregate(
            total=Sum('total_price')
        )['total'] or 0
        
        order_count = orders.count()
        
        return {
            'revenue': revenue,
            'order_count': order_count,
            'start_date': start_date,
            'end_date': end_date
        }
    
    @staticmethod
    def get_revenue_by_month(year, month):
        """Tính toán tổng doanh thu thu được trong một tháng cụ thể của một năm nhất định"""
        from datetime import date
        import calendar
        
        # Lấy ngày đầu và cuối tháng
        first_day = date(year, month, 1)
        last_day = date(year, month, calendar.monthrange(year, month)[1])
        
        return ReportService.get_revenue_by_date_range(first_day, last_day)
    
    @staticmethod
    def get_top_pizzas(limit=10, days_back=30):
        """Lấy pizza bán chạy nhất (US-11)"""
        start_date = timezone.now() - timedelta(days=days_back)
        
        # Aggregate pizza sales
        pizza_sales = OrderItem.objects.filter(
            order__status__in=['completed', 'shipping', 'preparing'],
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
        results = []
        
        for i in range(days, -1, -1):
            date = (timezone.now() - timedelta(days=i)).date()
            daily_revenue = Order.objects.filter(
                status__in=['completed', 'shipping', 'preparing'],
                created_at__date=date
            ).aggregate(Sum('total_price'))['total_price__sum'] or 0
            
            results.append({
                'date': date,
                'revenue': daily_revenue,
                'formatted_date': date.strftime('%d/%m')
            })
        
        return results
    
    @staticmethod
    def get_order_statistics():
        """Tính toán các con số thống kê tổng quát về đơn hàng và doanh thu"""
        stats = Order.objects.aggregate(
            total_orders=Count('id'),
            completed_orders=Count('id', filter=Q(status='completed')),
            pending_orders=Count('id', filter=Q(status='pending')),
            cancelled_orders=Count('id', filter=Q(status='cancelled')),
            total_revenue=Sum('total_price', filter=Q(status__in=['completed', 'shipping', 'preparing']))
        )
        
        # Tính mặc định
        stats['total_revenue'] = stats['total_revenue'] or 0
        stats['average_order_value'] = (
            stats['total_revenue'] / stats['completed_orders'] 
            if stats['completed_orders'] > 0 else 0
        )
        
        return stats

