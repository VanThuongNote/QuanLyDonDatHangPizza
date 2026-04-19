from django.urls import path
from . import views

urlpatterns = [
    path('menu/', views.menu_view, name='menu'),
    path('api/menu/', views.menu_api, name='menu_api'),
    path('api/menu/add/', views.add_menu_item, name='add_menu_item'),
    path('api/menu/delete/<str:product_type>/<int:product_id>/', views.delete_menu_item, name='delete_menu_item'),
    path('product/<str:product_type>/<int:product_id>/', views.product_detail, name='product_detail'),
    path('management/', views.product_management, name='product_management'),
    path('toggle-availability/<str:product_type>/<int:product_id>/', views.toggle_availability, name='toggle_availability'),
    path('add/<str:product_type>/', views.add_product, name='add_product'),
    path('edit/<str:product_type>/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete/<str:product_type>/<int:product_id>/', views.delete_product, name='delete_product'),
    path('update-stock/<str:product_type>/<int:product_id>/', views.update_stock, name='update_stock'),
]