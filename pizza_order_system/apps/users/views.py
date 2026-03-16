from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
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
    """Xử lý giao diện đăng ký (UC-01)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        name = request.POST.get('name')
        phone = request.POST.get('phone')

        # Kiểm tra mật khẩu tối thiểu 4 ký tự
        if len(password) < 4:
            messages.error(request, "Mật khẩu phải có ít nhất 4 ký tự!")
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
    """Xử lý giao diện đăng nhập (UC-02)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = UserService.authenticate_user(request, email, password)
        if user:
            return redirect('home')
        else:
            messages.error(request, "Sai email hoặc mật khẩu")
            
    return render(request, 'users/login.html')

def logout_view(request):
    """Xử lý đăng xuất"""
    logout(request)
    return redirect('home')

def staff_list_view(request):
    """Quản lý danh sách nhân viên (US-12)"""
    # Chỉ admin/superuser mới xem được
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền quản lý nhân viên')
        return redirect('home')
    
    # Lấy danh sách staff
    staff_list = User.objects.filter(is_staff=True).order_by('-date_joined')
    
    context = {
        'staff_list': staff_list,
        'total_staff': staff_list.count()
    }
    
    return render(request, 'users/staff_list.html', context)

def add_staff_view(request):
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
        role = request.POST.get('role', 'staff')
        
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
                is_staff=True,
                role='staff'
            )
            
            messages.success(request, f'✅ Thêm nhân viên {name} thành công!')
            return redirect('staff_list')
            
        except Exception as e:
            messages.error(request, f'Lỗi: {str(e)}')
            return render(request, 'users/add_staff.html')
    
    return render(request, 'users/add_staff.html')

def edit_staff_view(request, staff_id):
    """Chỉnh sửa thông tin nhân viên"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền chỉnh sửa nhân viên')
        return redirect('home')
    
    try:
        staff = User.objects.get(id=staff_id, is_staff=True)
    except User.DoesNotExist:
        messages.error(request, 'Không tìm thấy nhân viên')
        return redirect('staff_list')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        
        if not all([name, phone]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return render(request, 'users/edit_staff.html', {'staff': staff})
        
        staff.first_name = name
        staff.phone = phone
        staff.save()
        
        messages.success(request, f'✅ Cập nhật nhân viên {name} thành công!')
        return redirect('staff_list')
    
    return render(request, 'users/edit_staff.html', {'staff': staff})

def delete_staff_view(request, staff_id):
    """Xóa nhân viên"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Bạn không có quyền xóa nhân viên')
        return redirect('home')
    
    try:
        staff = User.objects.get(id=staff_id, is_staff=True)
        staff_name = staff.first_name
        staff.is_staff = False
        staff.is_active = False
        staff.save()
        
        messages.success(request, f'✅ Vô hiệu hóa nhân viên {staff_name} thành công!')
    except User.DoesNotExist:
        messages.error(request, 'Không tìm thấy nhân viên')
    
    return redirect('staff_list')