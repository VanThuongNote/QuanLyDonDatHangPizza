from django.urls import path
from .views import cart_view, order_history_view, kitchen_view
from .import views

urlpatterns = [
    path('cart/', cart_view, name='cart'),
    path('history/', order_history_view, name='order_history'),
    path('kitchen/', kitchen_view, name='kitchen'),
    path('pizza/<int:pizza_id>/', views.pizza_detail, name='pizza_detail'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('payment/', views.payment_view, name='payment'),
    path('remove/<int:index>/', views.remove_from_cart, name='remove_from_cart'),
]
