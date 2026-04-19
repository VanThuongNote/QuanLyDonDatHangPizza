"""
URL configuration for pizza_order_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from apps.orders.views import home_view
from apps.products.views import menu_view
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'), 
    path('menu/', menu_view, name='menu'),  
    path('about/', TemplateView.as_view(template_name='pages/about_us.html'), name='about_us'),
    path('promotions/', TemplateView.as_view(template_name='pages/promotions.html'), name='promotions'),
    path('', include('apps.products.urls')),
    path('', include('apps.users.urls')),
    path('orders/', include('apps.orders.urls')),  
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)