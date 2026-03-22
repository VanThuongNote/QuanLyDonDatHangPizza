# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404
from .models import Category, Pizza, Topping, Size, Drink, SideDish

class ProductService:
    @staticmethod
    def get_all_available_pizzas():
        """Lấy danh sách tất cả các loại pizza đang sẵn sàng phục vụ"""
        return Pizza.objects.filter(is_available=True)

    @staticmethod
    def get_all_available_toppings():
        """Lấy danh sách tất cả các loại topping đang sẵn sàng phục vụ"""
        return Topping.objects.filter(is_available=True)

    @staticmethod
    def get_pizza_by_id(pizza_id):
        """Tìm kiếm thông tin pizza dựa trên ID cụ thể"""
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
    
    all_toppings = ProductService.get_all_available_toppings()
    all_sizes = Size.objects.all()
    
    context = {
        'pizzas': pizzas,
        'drinks': drinks,
        'toppings': toppings,
        'side_dishes': side_dishes,
        'categories': categories,
        'selected_category': selected_category,
        'all_toppings': all_toppings,
        'all_sizes': all_sizes
    }
    
    return render(request, 'products/menu.html', context)

@login_required
def product_management(request):
    """Trang quản lý sản phẩm (Chỉ Manager/Admin)"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền truy cập trang này')
        return redirect('home')
    
    from .models import Pizza, Drink, SideDish
    pizzas = Pizza.objects.all()
    drinks = Drink.objects.all()
    side_dishes = SideDish.objects.all()
    
    context = {
        'pizzas': pizzas,
        'drinks': drinks,
        'side_dishes': side_dishes,
    }
    return render(request, 'products/management.html', context)

@login_required
def toggle_availability(request, product_type, product_id):
    """Bật/tắt trạng thái sẵn sàng của sản phẩm"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
    
    from .models import Pizza, Drink, SideDish
    if product_type == 'pizza':
        obj = get_object_or_404(Pizza, id=product_id)
    elif product_type == 'drink':
        obj = get_object_or_404(Drink, id=product_id)
    else:
        obj = get_object_or_404(SideDish, id=product_id)
        
    obj.is_available = not obj.is_available
    obj.save()
    
    messages.success(request, f'Đã cập nhật trạng thái cho {obj.name}')
    return redirect('product_management')


def product_detail(request, product_type, product_id):
    """Hiển thị trang chi tiết sản phẩm (Pizza, Drink, Side Dish)"""
    toppings = None
    image_folder = ''

    if product_type == 'pizza':
        product = get_object_or_404(Pizza, id=product_id)
        toppings = Topping.objects.filter(is_available=True)
        image_folder = 'pictures/pizza/'
    elif product_type == 'drink':
        product = get_object_or_404(Drink, id=product_id)
        image_folder = 'pictures/water/'
    elif product_type == 'side_dish':
        product = get_object_or_404(SideDish, id=product_id)
        image_folder = 'pictures/other/'
    else:
        raise Http404("Loại sản phẩm không hợp lệ")

    context = {
        'product': product,
        'product_type': product_type,
        'toppings': toppings,
        'image_folder': image_folder,
    }
    return render(request, 'products/product_detail.html', context)

@login_required
def add_product(request, product_type):
    """Thêm sản phẩm mới (Manager/Admin)"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        stock = request.POST.get('stock', 0)
        description = request.POST.get('description', '')
        category_id = request.POST.get('category')
        image = request.FILES.get('image')
        
        try:
            category = Category.objects.get(id=category_id) if category_id else None
            
            if product_type == 'pizza':
                Pizza.objects.create(name=name, base_price=price, stock_quantity=stock, description=description, category=category, image=image)
            elif product_type == 'drink':
                Drink.objects.create(name=name, price=price, stock_quantity=stock, description=description, category=category, image=image)
            elif product_type == 'side_dish':
                SideDish.objects.create(name=name, price=price, stock_quantity=stock, description=description, category=category, image=image)
            elif product_type == 'topping':
                Topping.objects.create(name=name, price=price, stock_quantity=stock, description=description, category=category, image=image)
            
            messages.success(request, f'✅ Đã thêm {name} thành công!')
            return redirect('product_management')
        except Exception as e:
            messages.error(request, f'Lỗi: {str(e)}')
            
    categories = Category.objects.all()
    return render(request, 'products/product_form.html', {
        'action': 'Thêm',
        'product_type': product_type,
        'categories': categories
    })

@login_required
def edit_product(request, product_type, product_id):
    """Chỉnh sửa sản phẩm hiện có (Manager/Admin)"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
    
    if product_type == 'pizza':
        product = get_object_or_404(Pizza, id=product_id)
    elif product_type == 'drink':
        product = get_object_or_404(Drink, id=product_id)
    elif product_type == 'side_dish':
        product = get_object_or_404(SideDish, id=product_id)
    elif product_type == 'topping':
        product = get_object_or_404(Topping, id=product_id)
        
    if request.method == 'POST':
        product.name = request.POST.get('name')
        if hasattr(product, 'base_price'):
            product.base_price = request.POST.get('price')
        else:
            product.price = request.POST.get('price')
        product.stock_quantity = request.POST.get('stock')
        product.description = request.POST.get('description', '')
        image = request.FILES.get('image')
        if image:
            product.image = image
        
        category_id = request.POST.get('category')
        if category_id:
            product.category = Category.objects.get(id=category_id)
            
        product.save()
        messages.success(request, f'✅ Đã cập nhật {product.name}!')
        return redirect('product_management')
        
    categories = Category.objects.all()
    return render(request, 'products/product_form.html', {
        'action': 'Sửa',
        'product': product,
        'product_type': product_type,
        'categories': categories
    })

@login_required
def delete_product(request, product_type, product_id):
    """Vô hiệu hóa sản phẩm (Manager/Admin)"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thực hiện thao tác này')
        return redirect('home')
        
    if product_type == 'pizza':
        product = get_object_or_404(Pizza, id=product_id)
    elif product_type == 'drink':
        product = get_object_or_404(Drink, id=product_id)
    elif product_type == 'side_dish':
        product = get_object_or_404(SideDish, id=product_id)
    elif product_type == 'topping':
        product = get_object_or_404(Topping, id=product_id)
        
    name = product.name
    product.is_available = False
    product.save()
    
    messages.success(request, f'🗑️ Đã ngừng kinh doanh sản phẩm {name}')
    return redirect('product_management')

@login_required
def update_stock(request, product_type, product_id):
    """Cập nhật nhanh số lượng tồn kho (Manager/Admin)"""
    if request.method != 'POST':
        return redirect('product_management')
        
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Hành động không hợp lệ')
        return redirect('home')
        
    new_stock = request.POST.get('stock')
    
    if product_type == 'pizza':
        product = get_object_or_404(Pizza, id=product_id)
    elif product_type == 'drink':
        product = get_object_or_404(Drink, id=product_id)
    elif product_type == 'side_dish':
        product = get_object_or_404(SideDish, id=product_id)
    elif product_type == 'topping':
        product = get_object_or_404(Topping, id=product_id)
        
    product.stock_quantity = new_stock
    product.save()
    
    messages.success(request, f'📦 Đã cập nhật kho cho {product.name}: {new_stock}')
    return redirect('product_management')
