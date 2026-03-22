from django.contrib import admin
from .models import Pizza, Topping, Size, PizzaSize, Drink, Category, SideDish

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Cấu hình quản lý danh mục trong trang quản trị (US-03)"""
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Topping)
class ToppingAdmin(admin.ModelAdmin):
    """Cấu hình quản lý topping trong trang quản trị (US-04)"""
    list_display = ('code', 'name', 'category', 'price', 'is_available')
    list_filter = ('is_available', 'category')
    search_fields = ('name', 'description')

@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    """Cấu hình quản lý kích thước pizza trong trang quản trị"""
    list_display = ('size', 'display_name')
    search_fields = ('display_name',)

class PizzaSizeInline(admin.TabularInline):
    """Cấu hình hiển thị kích thước và giá tiền trực tiếp trong trang chỉnh sửa Pizza"""
    model = PizzaSize
    extra = 3
    fields = ('size', 'price')

@admin.register(Pizza)
class PizzaAdmin(admin.ModelAdmin):
    """Cấu hình quản lý Pizza và các kích thước đi kèm trong trang quản trị"""
    list_display = ('code', 'name', 'category', 'base_price', 'is_available')
    list_filter = ('is_available', 'category')
    search_fields = ('name', 'description')
    inlines = [PizzaSizeInline]

@admin.register(Drink)
class DrinkAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category', 'price', 'is_available')
    list_filter = ('is_available', 'category')
    search_fields = ('name', 'description')

@admin.register(SideDish)
class SideDishAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category', 'price', 'is_available')
    list_filter = ('is_available', 'category')
    search_fields = ('name', 'description')
