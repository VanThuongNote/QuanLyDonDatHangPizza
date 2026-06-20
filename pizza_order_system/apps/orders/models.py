from django.db import models
from django.conf import settings
from apps.products.models import Pizza, Topping, Drink, SideDish
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
# Create your models here.


class Order(models.Model):
    """Thông tin tổng quát về đơn hàng của khách hàng (US-05, US-06)"""
    STATUS_CHOICES = (
        ('pending', 'Chờ xử lý'),
        ('confirmed', 'Đã xác nhận'),
        ('preparing', 'Đang làm'),
        ('ready', 'Sẵn sàng'),
        ('shipping', 'Đang giao'),
        ('completed', 'Hoàn tất'),
        ('cancelled', 'Đã hủy'),
    )
    DELIVERY_METHOD_CHOICES = (
        ('delivery', 'Giao hàng tận nơi'),
        ('pickup', 'Đến quán lấy'),
        ('dine_in', 'Tại bàn'),
        ('takeaway', 'Mang đi'),
    )
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    
    # Thông tin giao hàng
    full_name = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    delivery_method = models.CharField(max_length=20, choices=DELIVERY_METHOD_CHOICES, default='delivery')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    delivery_staff = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')
    total_price = models.DecimalField(max_digits=12, decimal_places=3)
    cancel_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"

class OrderItem(models.Model):
    """Chi tiết từng mặt hàng trong một đơn hàng cụ thể"""
    SIZE_CHOICES = (
        ('S', 'Small'),
        ('M', 'Medium'),
        ('L', 'Large'),
    )
    PRODUCT_TYPE_CHOICES = (
        ('pizza', 'Pizza'),
        ('drink', 'Đồ uống'),
        ('side_dish', 'Món khác'),
    )
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    
    # Support multiple product types
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPE_CHOICES, default='pizza')
    pizza = models.ForeignKey(Pizza, on_delete=models.CASCADE, null=True, blank=True)
    drink = models.ForeignKey(Drink, on_delete=models.CASCADE, null=True, blank=True)
    side_dish = models.ForeignKey(SideDish, on_delete=models.CASCADE, null=True, blank=True)
    
    size = models.CharField(max_length=1, choices=SIZE_CHOICES, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=12, decimal_places=3)
    toppings = models.ManyToManyField(Topping, blank=True)

    def get_product_name(self):
        if self.product_type == 'pizza' and self.pizza:
            return self.pizza.name
        elif self.product_type == 'drink' and self.drink:
            return self.drink.name
        elif self.product_type == 'side_dish' and self.side_dish:
            return self.side_dish.name
        return "Unknown"

    def get_product_image(self):
        image = None
        if self.product_type == 'pizza' and self.pizza:
            image = self.pizza.image
        elif self.product_type == 'drink' and self.drink:
            image = self.drink.image
        elif self.product_type == 'side_dish' and self.side_dish:
            image = self.side_dish.image
        # Return None if image field is empty
        if image and image.name:
            return image
        return None

    def get_product_image_url(self):
        """Trả về URL ảnh sản phẩm hoặc None nếu không có ảnh"""
        image = self.get_product_image()
        if image:
            return image.url
        return None

    def __str__(self):
        product_name = self.get_product_name()
        if self.size:
            return f"{self.quantity}x {product_name} ({self.size})"
        return f"{self.quantity}x {product_name}"


class Notification(models.Model):
    """Thông báo cho nhân viên, shipper, khách hàng về trạng thái đơn hàng"""
    NOTIFICATION_TYPES = (
        ('order_placed', 'Đơn được đặt'),
        ('order_confirmed', 'Đơn được xác nhận'),
        ('order_preparing', 'Đang chuẩn bị'),
        ('order_ready', 'Sẵn sàng giao'),
        ('order_shipping', 'Đang giao hàng'),
        ('order_completed', 'Giao hoàn tất'),
        ('order_cancelled', 'Đơn bị hủy'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Notifications'
    
    def __str__(self):
        return f"{self.get_notification_type_display()} - {self.user.username}"