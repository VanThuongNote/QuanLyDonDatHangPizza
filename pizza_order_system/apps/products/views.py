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
    """Hiển thị danh sách pizza, đồ uống, topping, món khác theo danh mục (US-03, US-04)"""
    from .models import Category, Drink, SideDish
    
    # Lấy danh mục được chọn từ URL hoặc form
    selected_category = request.GET.get('category', 'all')
    
    # Lấy tất cả danh mục
    categories = Category.objects.all()
    
    # Khởi tạo dữ liệu sản phẩm
    pizzas = []
    drinks = []
    toppings = []
    side_dishes = []
    
    # Lọc theo danh mục được chọn
    if selected_category == 'all':
        pizzas = Pizza.objects.filter(is_available=True)
        drinks = Drink.objects.filter(is_available=True)
        toppings = ProductService.get_all_available_toppings()
        side_dishes = SideDish.objects.filter(is_available=True)
    elif selected_category == 'pizza':
        pizzas = Pizza.objects.filter(is_available=True, category__slug='pizza')
    elif selected_category == 'drinks':
        drinks = Drink.objects.filter(is_available=True, category__slug='nuoc-uong')
    elif selected_category == 'toppings':
        toppings = ProductService.get_all_available_toppings()
    elif selected_category == 'side_dishes':
        side_dishes = SideDish.objects.filter(is_available=True, category__slug='mon-khac')
    
    context = {
        'pizzas': pizzas,
        'drinks': drinks,
        'toppings': toppings,
        'side_dishes': side_dishes,
        'categories': categories,
        'selected_category': selected_category
    }
    
    return render(request, 'products/menu.html', context)

