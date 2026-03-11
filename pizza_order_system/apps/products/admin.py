from django.contrib import admin
from .models import Pizza, Topping

@admin.register(Topping)
class ToppingAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_available')
    list_filter = ('is_available',)
    search_fields = ('name',)

@admin.register(Pizza)
class PizzaAdmin(admin.ModelAdmin):
    list_display = ('name', 'base_price', 'is_available')
    list_filter = ('is_available',)
    search_fields = ('name', 'description')

