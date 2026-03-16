from django.db import models
from django.conf import settings
from apps.products.models import Pizza, Topping, Drink, SideDish
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
# Create your models here.


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Chờ xử lý'),
        ('preparing', 'Đang làm'),
        ('shipping', 'Đang giao'),
        ('completed', 'Hoàn tất'),
        ('cancelled', 'Đã hủy'),
    )
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=12, decimal_places=3)
    cancel_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"

class OrderItem(models.Model):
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

    def __str__(self):
        product_name = self.get_product_name()
        if self.size:
            return f"{self.quantity}x {product_name} ({self.size})"
        return f"{self.quantity}x {product_name}"