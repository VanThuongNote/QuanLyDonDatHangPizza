from django.urls import path
from .views import cart_view, order_history_view, kitchen_view
from .import views

urlpatterns = [
    path('cart/', cart_view, name='cart'),
    path('history/', order_history_view, name='order_history'),
    path('detail/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('kitchen/', kitchen_view, name='kitchen'),
    path('pizza/<int:pizza_id>/', views.pizza_detail, name='pizza_detail'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('payment/', views.payment_view, name='payment'),
    path('process-payment/', views.process_payment, name='process_payment'),
    path('payment-success/<int:order_id>/', views.payment_success_view, name='payment_success'),
    path('remove/<int:index>/', views.remove_from_cart, name='remove_from_cart'),
    # Kitchen staff endpoints (US-08, US-09)
    path('update-status/<int:order_id>/<str:new_status>/', views.update_order_status, name='update_order_status'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    # Reports (US-10, US-11)
    path('reports/revenue/', views.revenue_report_view, name='revenue_report'),
    path('reports/best-sellers/', views.best_seller_report_view, name='best_seller_report'),
]