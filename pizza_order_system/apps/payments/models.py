from django.db import models
from apps.orders.models import Order

class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = (
        ('cod', 'Tiền mặt (COD)'),
        ('qr_transfer', 'Chuyển khoản QR'),
        ('momo', 'Ví MoMo'),
        ('card', 'Thẻ ngân hàng'),
    )
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=3)
    is_paid = models.BooleanField(default=False)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order #{self.order.id} - {self.get_method_display()} - {'Paid' if self.is_paid else 'Pending'}"