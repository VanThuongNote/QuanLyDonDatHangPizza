from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import User

class UserService:
    @staticmethod
    def register_user(email, password, name, phone):
        """Logic đăng ký người dùng (US-01)"""
        if User.objects.filter(email=email).exists():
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
        
        try:
            UserService.register_user(email, password, name, phone)
            messages.success(request, "Đăng ký thành công! Vui lòng đăng nhập.")
            return redirect('login')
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
