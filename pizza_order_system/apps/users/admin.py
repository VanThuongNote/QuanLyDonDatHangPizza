from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'phone', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    
    # Thêm trường tùy chỉnh vào form chỉnh sửa
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Thông tin bổ sung', {'fields': ('role', 'phone', 'address', 'avatar')}),
    )
    
    # Thêm trường tùy chỉnh vào form tạo mới
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Thông tin bổ sung', {'fields': ('role', 'phone', 'address', 'avatar')}),
    )
    
    search_fields = ('username', 'email', 'first_name', 'phone')