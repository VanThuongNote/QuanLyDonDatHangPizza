# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from .models import Category, Pizza, Topping, Size, Drink, SideDish, PizzaSize
import json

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
@csrf_exempt
def add_menu_item(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            product_type = data.get('type')
            name = data.get('name')
            price = data.get('price')
            stock = data.get('stock', 0)
            description = data.get('description', '')
            category_id = data.get('category_id')

            category = None
            if category_id:
                category = Category.objects.get(id=category_id)

            if product_type == 'pizza':
                product = Pizza.objects.create(
                    name=name,
                    base_price=price,
                    stock_quantity=stock,
                    description=description,
                    category=category,
                    is_available=True
                )

            elif product_type == 'drink':
                product = Drink.objects.create(
                    name=name,
                    price=price,
                    stock_quantity=stock,
                    description=description,
                    category=category,
                    is_available=True
                )

            elif product_type == 'topping':
                product = Topping.objects.create(
                    name=name,
                    price=price,
                    stock_quantity=stock,
                    description=description,
                    category=category,
                    is_available=True
                )

            elif product_type == 'side_dish':
                product = SideDish.objects.create(
                    name=name,
                    price=price,
                    stock_quantity=stock,
                    description=description,
                    category=category,
                    is_available=True
                )

            else:
                return JsonResponse({"error": "Invalid product type"}, status=400)

            return JsonResponse({
                "status": "success",
                "message": "Created successfully",
                "id": product.id
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Only POST allowed"}, status=405)

@csrf_exempt
def delete_menu_item(request, product_type, product_id):
    if request.method == 'DELETE':
        try:
            if product_type == 'pizza':
                product = Pizza.objects.get(id=product_id)
            elif product_type == 'drink':
                product = Drink.objects.get(id=product_id)
            elif product_type == 'topping':
                product = Topping.objects.get(id=product_id)
            elif product_type == 'side_dish':
                product = SideDish.objects.get(id=product_id)
            else:
                return JsonResponse({"error": "Invalid product type"}, status=400)

            # ❗ Khuyên dùng: không xoá hẳn, chỉ disable
            product.is_available = False
            product.save()

            return JsonResponse({
                "status": "success",
                "message": "Deleted successfully"
            }, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=404)

    return JsonResponse({"error": "Only DELETE allowed"}, status=405)

def menu_view(request):
    """Hiển thị danh sách pizza, đồ uống, topping, món khác theo danh mục (US-03, US-04)"""
    from .models import Category, Drink, SideDish
    
    # Lấy danh mục được chọn từ URL hoặc form
    selected_category = request.GET.get('category', 'all')
    search_query = request.GET.get('search', '').strip()
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    pizza_size = request.GET.get('size', 'all')  # S, M, L, or all
    stock_filter = request.GET.get('stock', 'all')  # in_stock, out_of_stock, or all
    page = request.GET.get('page', 1)
    
    # Lấy tất cả danh mục
    categories = Category.objects.all()
    
    # Khởi tạo dữ liệu sản phẩm
    from apps.products.models import Pizza, Topping, Drink, SideDish
    pizzas = Pizza.objects.none()
    drinks = Drink.objects.none()
    toppings = Topping.objects.none()
    side_dishes = SideDish.objects.none()
    
    # Lọc theo danh mục được chọn
    if selected_category == 'all':
        pizzas = Pizza.objects.filter(is_available=True)
        drinks = Drink.objects.filter(is_available=True)
        toppings = ProductService.get_all_available_toppings()
        side_dishes = SideDish.objects.filter(is_available=True)
    elif selected_category == 'pizza':
        pizzas = Pizza.objects.filter(is_available=True)
    elif selected_category == 'drinks':
        drinks = Drink.objects.filter(is_available=True)
    elif selected_category == 'toppings':
        toppings = ProductService.get_all_available_toppings()
    elif selected_category == 'side_dishes':
        side_dishes = SideDish.objects.filter(is_available=True)
    
    # Apply search query (Improved: AND matching for multiple keywords)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            pizzas = pizzas.filter(Q(name__icontains=term) | Q(description__icontains=term))
            drinks = drinks.filter(Q(name__icontains=term) | Q(description__icontains=term))
            toppings = toppings.filter(Q(name__icontains=term) | Q(description__icontains=term))
            side_dishes = side_dishes.filter(Q(name__icontains=term) | Q(description__icontains=term))
    
    # Apply price filter
    if price_min:
        try:
            min_price = float(price_min)
            pizzas = pizzas.filter(base_price__gte=min_price)
            drinks = drinks.filter(price__gte=min_price)
            toppings = toppings.filter(price__gte=min_price)
            side_dishes = side_dishes.filter(price__gte=min_price)
        except (ValueError, TypeError):
            pass
    
    if price_max:
        try:
            max_price = float(price_max)
            pizzas = pizzas.filter(base_price__lte=max_price)
            drinks = drinks.filter(price__lte=max_price)
            toppings = toppings.filter(price__lte=max_price)
            side_dishes = side_dishes.filter(price__lte=max_price)
        except (ValueError, TypeError):
            pass
    
    # Apply stock filter
    if stock_filter == 'in_stock':
        pizzas = pizzas.filter(stock_quantity__gt=0)
        drinks = drinks.filter(stock_quantity__gt=0)
        toppings = toppings.filter(stock_quantity__gt=0)
        side_dishes = side_dishes.filter(stock_quantity__gt=0)
    elif stock_filter == 'out_of_stock':
        pizzas = pizzas.filter(stock_quantity=0)
        drinks = drinks.filter(stock_quantity=0)
        toppings = toppings.filter(stock_quantity=0)
        side_dishes = side_dishes.filter(stock_quantity=0)
    
    # Apply pizza size filter (only for pizzas)
    if pizza_size != 'all' and (selected_category == 'pizza' or selected_category == 'all'):
        # Filter PizzaSize entries by size, then get associated pizzas
        pizza_sizes_filtered = PizzaSize.objects.filter(size__size=pizza_size).values_list('pizza_id', flat=True)
        pizzas = pizzas.filter(id__in=pizza_sizes_filtered)
    
    # Combine all products for pagination
    all_products = []
    for pizza in pizzas:
        all_products.append({'type': 'pizza', 'product': pizza})
    for drink in drinks:
        all_products.append({'type': 'drink', 'product': drink})
    for topping in toppings:
        all_products.append({'type': 'topping', 'product': topping})
    for side in side_dishes:
        all_products.append({'type': 'side_dish', 'product': side})
    
    # Pagination - 6 items per page for testing
    paginator = Paginator(all_products, 6)
    paginated_products = paginator.get_page(page)
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    all_toppings = ProductService.get_all_available_toppings()
    all_sizes = Size.objects.all()
    
    # Separate products by type after pagination
    paginated_pizzas = [p['product'] for p in paginated_products if p['type'] == 'pizza']
    paginated_drinks = [p['product'] for p in paginated_products if p['type'] == 'drink']
    paginated_toppings = [p['product'] for p in paginated_products if p['type'] == 'topping']
    paginated_side_dishes = [p['product'] for p in paginated_products if p['type'] == 'side_dish']
    
    context = {
        'products': paginated_products.object_list,
        'pizzas': paginated_pizzas,
        'drinks': paginated_drinks,
        'toppings': paginated_toppings,
        'side_dishes': paginated_side_dishes,
        'categories': categories,
        'selected_category': selected_category,
        'all_toppings': all_toppings,
        'all_sizes': all_sizes,
        'search_query': search_query,
        'price_min': price_min,
        'price_max': price_max,
        'pizza_size': pizza_size,
        'stock_filter': stock_filter,
        'page_obj': paginated_products,
    }
    
    return render(request, 'products/menu.html', context)

@login_required
def product_management(request):
    """Trang quản lý sản phẩm (Chỉ Manager/Admin) với Search, Filter, Pagination"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền truy cập trang này')
        return redirect('home')
    
    from .models import Pizza, Drink, SideDish, Topping
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    stock_filter = request.GET.get('stock', 'all')
    page = request.GET.get('page', 1)
    
    # Base querysets with explicit ordering for pagination
    pizzas = Pizza.objects.all().order_by('-id')
    toppings = Topping.objects.all().order_by('-id')
    drinks = Drink.objects.all().order_by('-id')
    side_dishes = SideDish.objects.all().order_by('-id')
    
    # Apply search query to all (Improved: AND matching for multiple keywords)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            pizzas = pizzas.filter(Q(name__icontains=term) | Q(description__icontains=term))
            toppings = toppings.filter(Q(name__icontains=term) | Q(description__icontains=term))
            drinks = drinks.filter(Q(name__icontains=term) | Q(description__icontains=term))
            side_dishes = side_dishes.filter(Q(name__icontains=term) | Q(description__icontains=term))
    
    # Apply stock filter
    if stock_filter == 'in_stock':
        pizzas = pizzas.filter(stock_quantity__gt=0)
        toppings = toppings.filter(stock_quantity__gt=0)
        drinks = drinks.filter(stock_quantity__gt=0)
        side_dishes = side_dishes.filter(stock_quantity__gt=0)
    elif stock_filter == 'out_of_stock':
        pizzas = pizzas.filter(stock_quantity=0)
        toppings = toppings.filter(stock_quantity=0)
        drinks = drinks.filter(stock_quantity=0)
        side_dishes = side_dishes.filter(stock_quantity=0)
    
    # Pagination - 5 items per page
    pizza_paginator = Paginator(pizzas, 5)
    topping_paginator = Paginator(toppings, 5)
    drink_paginator = Paginator(drinks, 5)
    side_paginator = Paginator(side_dishes, 5)
    
    # Use the same page number for simple implementation
    page_num = request.GET.get('page', 1)
    pizza_page = pizza_paginator.get_page(page_num)
    topping_page = topping_paginator.get_page(page_num)
    drink_page = drink_paginator.get_page(page_num)
    side_page = side_paginator.get_page(page_num)

    # Calculate extra GET params
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'pizzas': pizza_page.object_list,
        'pizza_page': pizza_page,
        'toppings': topping_page.object_list,
        'topping_page': topping_page,
        'drinks': drink_page.object_list,
        'drink_page': drink_page,
        'side_dishes': side_page.object_list,
        'side_page': side_page,
        'search_query': search_query,
        'current_stock': stock_filter,
        'extra_params': extra_params,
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


def menu_api(request):
    pizzas = Pizza.objects.filter(is_available=True)
    drinks = Drink.objects.filter(is_available=True)
    toppings = Topping.objects.filter(is_available=True)
    side_dishes = SideDish.objects.filter(is_available=True)

    data = {
        "pizzas": list(pizzas.values()),
        "drinks": list(drinks.values()),
        "toppings": list(toppings.values()),
        "side_dishes": list(side_dishes.values()),
    }

    return JsonResponse(data, safe=False)