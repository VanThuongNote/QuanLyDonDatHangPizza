from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q
import os
from .models import User

class UserService:
    @staticmethod
    def register_user(email, password, name, phone):
        """Logic đăng ký người dùng (US-01)"""
        if User.objects.filter(username=email).exists():
            raise ValueError("Email đã được sử dụng")
        
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name,
            phone=phone
        )
        return user

    @staticmethod
    def authenticate_user(request, email, password):
        """Logic đăng nhập (US-02)"""
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return user
        return None

def register_view(request):
    """Xử lý quy trình đăng ký tài khoản mới cho khách hàng (US-01)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        name = request.POST.get('name')
        phone = request.POST.get('phone')

        # Kiểm tra mật khẩu tối thiểu 6 ký tự
        if len(password) < 6:
            messages.error(request, "Mật khẩu phải có ít nhất 6 ký tự!")
            return redirect('register')

        try:
            # tạo user và gán vào biến
            user = UserService.register_user(email, password, name, phone)
            # login luôn
            login(request, user)
            messages.success(request, "Đăng ký thành công! Chào mừng đến PizzaHub.")
            return redirect('home')

        except ValueError as e:
            messages.error(request, str(e))

    return render(request, 'users/register.html')

def login_view(request):
    """Thực hiện xác thực và đăng nhập cho người dùng (Khách hàng hoặc Nhân viên) (US-02)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = UserService.authenticate_user(request, email, password)
        if user:
            # Điều hướng dựa trên vai trò
            if user.role == 'kitchen':
                return redirect('kitchen')
            elif user.role == 'delivery':
                return redirect('delivery_dashboard')
            elif user.role == 'service':
                return redirect('service_dashboard')
            elif user.role == 'manager':
                return redirect('staff_list')
            
            return redirect('home')
        else:
            messages.error(request, "Sai email hoặc mật khẩu")
            
    return render(request, 'users/login.html')

def logout_view(request):
    """Đăng xuất tài khoản người dùng và xóa session"""
    """Xử lý đăng xuất"""
    logout(request)
    return redirect('home')

def staff_dashboard(request):
    """Hiển thị bảng điều khiển dành cho nhân viên (Theo dõi đơn hàng, doanh thu) (US-10)"""
    """Quản lý danh sách nhân viên (US-12)"""
    # Chỉ admin/superuser mới xem được
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền quản lý nhân viên')
        return redirect('home')
    
    # Lấy danh sách users
    staff_list = User.objects.all().order_by('-date_joined')
    
    context = {
        'staff_list': staff_list,
        'total_staff': staff_list.count()
    }
    
    return render(request, 'users/staff_list.html', context)

def staff_list_view(request):
    """Hiển thị danh sách tất cả nhân viên trong hệ thống (Dành cho quản trị viên) với Search, Filter, Pagination (US-12)"""
    """Quản lý danh sách nhân viên (US-12)"""
    # Chỉ admin/superuser mới xem được
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền quản lý nhân viên')
        return redirect('home')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    role_filter = request.GET.get('role', 'all')
    page = request.GET.get('page', 1)
    
    # Lấy danh sách tất cả người dùng
    staff_list = User.objects.all().order_by('-date_joined')
    
    # Apply search query (Improved: AND matching for name, email, phone, username)
    if search_query:
        search_terms = search_query.split()
        for term in search_terms:
            staff_list = staff_list.filter(
                Q(first_name__icontains=term) | 
                Q(last_name__icontains=term) | 
                Q(username__icontains=term) | 
                Q(email__icontains=term) | 
                Q(phone__icontains=term)
            )
    
    # Apply role filter
    if role_filter and role_filter != 'all':
        staff_list = staff_list.filter(role=role_filter)
    
    # Pagination - 5 items per page
    paginator = Paginator(staff_list, 5)
    page_obj = paginator.get_page(page)
    
    # Calculate extra GET params for pagination
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    extra_params = '&' + query_params.urlencode() if query_params else ''
    
    context = {
        'page_obj': page_obj,
        'staff_list': page_obj.object_list,
        'total_staff': User.objects.count(),
        'search_query': search_query,
        'current_role': role_filter,
        'extra_params': extra_params,
    }
    
    return render(request, 'users/staff_list.html', context)

def add_staff_view(request):
    """Thêm một tài khoản nhân viên mới vào hệ thống (US-12)"""
    """Thêm nhân viên mới (US-12)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền thêm nhân viên')
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        role = request.POST.get('role', 'kitchen')
        position = request.POST.get('position', '').strip()
        
        # Validation
        if not all([email, password, name, phone]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return render(request, 'users/add_staff.html')
        
        # Kiểm tra email trùng
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email này đã được sử dụng')
            return render(request, 'users/add_staff.html')
        
        # Kiểm tra mật khẩu
        if len(password) < 6:
            messages.error(request, 'Mật khẩu phải có ít nhất 6 ký tự')
            return render(request, 'users/add_staff.html')
        
        try:
            # Tạo user nhân viên
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=name,
                phone=phone,
                role=role,
                position=position,
                is_staff=True
            )
            
            messages.success(request, f'✅ Thêm nhân viên {name} thành công!')
            return redirect('staff_list')
            
        except Exception as e:
            messages.error(request, f'Lỗi: {str(e)}')
            return render(request, 'users/add_staff.html')
    
    return render(request, 'users/add_staff.html')

def edit_staff_view(request, staff_id):
    """Chỉnh sửa thông tin cá nhân của một nhân viên cụ thể trong hệ thống (US-12)"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền chỉnh sửa nhân viên')
        return redirect('home')
    
    try:
        staff = User.objects.get(id=staff_id)
    except User.DoesNotExist:
        messages.error(request, 'Không tìm thấy người dùng')
        return redirect('staff_list')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        role = request.POST.get('role', staff.role)
        position = request.POST.get('position', staff.position).strip()
        
        if not all([name, phone, role]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return render(request, 'users/edit_staff.html', {'staff': staff})
        
        staff.first_name = name
        staff.phone = phone
        staff.role = role
        staff.position = position
        staff.save()
        
        messages.success(request, f'✅ Cập nhật nhân viên {name} thành công!')
        return redirect('staff_list')
    
    return render(request, 'users/edit_staff.html', {'staff': staff})

def delete_staff_view(request, staff_id):
    """Xóa tài khoản nhân viên khỏi hệ thống dựa trên ID (US-12)"""
    """Xóa nhân viên"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xóa nhân viên')
        return redirect('home')
    
    if request.method != 'POST':
        return redirect('staff_list')
    
    try:
        staff = User.objects.get(id=staff_id)
        if staff.id == request.user.id:
            messages.error(request, 'Bạn không thể tự vô hiệu hóa tài khoản của mình')
            return redirect('staff_list')
        staff_name = staff.first_name or staff.username
        # Vô hiệu hóa tk (cho cả user thường)
        staff.is_active = False 
        staff.is_staff = False
        staff.save()
        
        messages.success(request, f'✅ Vô hiệu hóa người dùng {staff_name} thành công!')
    except User.DoesNotExist:
        messages.error(request, 'Không tìm thấy người dùng')
    
    return redirect('staff_list')

def profile_view(request):
    """Hiển thị thông tin cá nhân của người dùng"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Lấy 5 đơn hàng gần nhất
    recent_orders = request.user.orders.all().order_by('-created_at')[:5]
    
    # Thống kê đơn giản
    total_orders = request.user.orders.count()
    completed_orders = request.user.orders.filter(status='completed').count()
    
    context = {
        'recent_orders': recent_orders,
        'total_orders': total_orders,
        'completed_orders': completed_orders,
    }
    
    return render(request, 'users/profile.html', context)

@login_required
def edit_profile_view(request):
    """Xử lý chỉnh sửa thông tin cá nhân (Họ tên, SĐT, Địa chỉ, Ảnh đại diện)"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        avatar = request.FILES.get('avatar')
        
        if not name or not phone:
            messages.error(request, 'Họ tên và Số điện thoại không được để trống')
            return render(request, 'users/edit_profile.html')
        
        user = request.user
        user.first_name = name
        user.phone = phone
        user.address = address
        
        if avatar:
            # Validate image using FileUploadValidator
            from .file_handlers import FileUploadValidator
            try:
                ValidationResult = FileUploadValidator.validate_image(avatar)
                # ImageField will save to media/user_files/{user_id}/avatars/{safe_filename}
                user.avatar = avatar
            except Exception as e:
                messages.error(request, f'❌ Lỗi file: {str(e)}')
                return render(request, 'users/edit_profile.html')
            
        user.save()
        
        messages.success(request, '✅ Cập nhật thông tin cá nhân thành công!')
        return redirect('profile')
        
    return render(request, 'users/edit_profile.html')

@login_required
def manager_dashboard(request):
    """Hiển thị bảng điều khiển tổng hợp dành cho quản lý"""
    if not (request.user.role == 'manager' or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền truy cập trang quản lý')
        return redirect('home')
    
    return render(request, 'manager/dashboard.html')