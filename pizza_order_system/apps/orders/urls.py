from django.urls import path
from .views import cart_view, order_history_view, kitchen_view
from .import views

urlpatterns = [
    path('cart/', cart_view, name='cart'),
    path('history/', order_history_view, name='order_history'),
    path('detail/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('kitchen/', kitchen_view, name='kitchen'),
    path('service/', views.service_dashboard, name='service_dashboard'),
    path('delivery/', views.delivery_dashboard, name='delivery_dashboard'),
    path('delivery/accept/<int:order_id>/', views.accept_delivery, name='accept_delivery'),
    path('pizza/<int:pizza_id>/', views.pizza_detail, name='pizza_detail'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('payment/', views.payment_view, name='payment'),
    path('process-payment/', views.process_payment, name='process_payment'),
    path('payment-success/<int:order_id>/', views.payment_success_view, name='payment_success'),
    path('remove/<int:index>/', views.remove_from_cart, name='remove_from_cart'),
    path('edit-cart/<int:index>/', views.edit_cart_item, name='edit_cart_item'),
    # Kitchen staff endpoints (US-08, US-09)
    path('update-status/<int:order_id>/<str:new_status>/', views.update_order_status, name='update_order_status'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    # Reports (US-10, US-11)
    path('reports/revenue/', views.revenue_report_view, name='revenue_report'),
    path('reports/best-sellers/', views.best_seller_report_view, name='best_seller_report'),
    path('api/check-new-orders/', views.check_new_orders, name='check_new_orders'),
    path('api/check-delivery-updates/', views.check_delivery_updates, name='check_delivery_updates'),
    path('api/check-order-status/<int:order_id>/', views.check_order_status, name='check_order_status'),
    path('mark-as-paid/<int:order_id>/', views.mark_as_paid, name='mark_as_paid'),
    path('reorder/<int:order_id>/', views.reorder_view, name='reorder_order'),
    # Notification endpoints
    path('api/notifications/', views.notifications_api, name='notifications_api'),
    path('api/notifications/mark-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('api/notifications/clear-all/', views.clear_all_notifications, name='clear_all_notifications'),
    path('api/notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
]