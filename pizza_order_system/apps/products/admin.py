from django.contrib import admin
from .models import Pizza, Topping, Size, PizzaSize, Drink, Category, SideDish

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Topping)
class ToppingAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category', 'price', 'is_available')
    list_filter = ('is_available', 'category')
    search_fields = ('name', 'description')

@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('size', 'display_name')
    search_fields = ('display_name',)

class PizzaSizeInline(admin.TabularInline):
    model = PizzaSize
    extra = 3
    fields = ('size', 'price')

@admin.register(Pizza)
class PizzaAdmin(admin.ModelAdmin):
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