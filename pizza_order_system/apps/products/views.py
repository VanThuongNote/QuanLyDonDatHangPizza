# Create your views here.
from django.shortcuts import render
from .models import Pizza, Topping

class ProductService:
    @staticmethod
    def get_all_available_pizzas():
        return Pizza.objects.filter(is_available=True)

    @staticmethod
    def get_all_available_toppings():
        return Topping.objects.filter(is_available=True)

    @staticmethod
    def get_pizza_by_id(pizza_id):
        return Pizza.objects.get(id=pizza_id)

def menu_view(request):
    """Hiển thị danh sách pizza và topping (US-03, US-04)"""
    pizzas = ProductService.get_all_available_pizzas()
    toppings = ProductService.get_all_available_toppings()
    return render(request, 'products/menu.html', {
        'pizzas': pizzas,
        'toppings': toppings
    })
