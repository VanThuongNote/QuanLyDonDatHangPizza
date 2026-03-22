from django.urls import path
from .views import register_view, login_view, logout_view, staff_list_view, add_staff_view, edit_staff_view, delete_staff_view, profile_view, edit_profile_view, manager_dashboard

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    # Staff Management (US-12)
    path('staff/', staff_list_view, name='staff_list'),
    path('staff/add/', add_staff_view, name='add_staff'),
    path('staff/<int:staff_id>/edit/', edit_staff_view, name='edit_staff'),
    path('staff/<int:staff_id>/delete/', delete_staff_view, name='delete_staff'),
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', edit_profile_view, name='edit_profile'),
    path('dashboard/', manager_dashboard, name='manager_dashboard'),
]

