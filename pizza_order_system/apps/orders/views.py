from django.shortcuts import render

# Create your views here.
# apps/orders/views/order_view.py

def home_view(request):
    # Hàm này bảo Django: "Khi ai đó vào trang chủ, hãy lấy file home.html ra"
    return render(request, 'home.html')