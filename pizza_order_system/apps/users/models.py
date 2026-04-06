from django.contrib.auth.models import AbstractUser
from django.db import models
from .file_handlers import upload_avatar_path

class User(AbstractUser):
    """Mô hình người dùng tùy chỉnh kế thừa từ AbstractUser, bao gồm thông tin khách hàng và nhân viên"""
    ROLE_CHOICES = (
        ('customer', 'Khách hàng'),
        ('kitchen', 'Nhân viên bếp'),
        ('service', 'Nhân viên phục vụ'),
        ('delivery', 'Nhân viên giao hàng'),
        ('manager', 'Quản lý'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True, verbose_name="Chức vụ")
    avatar = models.ImageField(
        upload_to=upload_avatar_path,
        blank=True,
        null=True,
        default='pictures/avatars/hinhdaidien.png',
        help_text='Ảnh đại diện tối đa 5MB (PNG, JPG, GIF, WebP)'
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"