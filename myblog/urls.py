"""
URL configuration for myblog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path
from mytask import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home & Dashboard
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('calculator/', views.calculator, name='calculator'),

    # Bill routes
    path('bills/', views.bill_list, name='bill_list'),
    path('bills/new/', views.bill_create, name='bill_create'),
    path('bills/<int:bill_id>/', views.bill_detail, name='bill_detail'),
    path('bills/<int:bill_id>/edit/', views.bill_edit, name='bill_edit'),
    path('bills/<int:bill_id>/delete/', views.bill_delete, name='bill_delete'),
    path('bills/<int:bill_id>/status/', views.bill_update_status, name='bill_update_status'),
    path('bills/<int:bill_id>/mark-paid/', views.bill_mark_paid, name='bill_mark_paid'),

    # Customer routes
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/new/', views.customer_create, name='customer_create'),
    path('customers/<int:customer_id>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:customer_id>/delete/', views.customer_delete, name='customer_delete'),
]