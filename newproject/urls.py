"""
URL configuration for newproject project.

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
from newapp import views
from newapp import admin_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin-panel/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/table/<str:table_name>/', admin_views.admin_table_view, name='admin_table_view'),
    path('admin-panel/table/<str:table_name>/add/', admin_views.admin_add_record, name='admin_add_record'),
    path('admin-panel/table/<str:table_name>/edit/<int:record_id>/', admin_views.admin_edit_record, name='admin_edit_record'),
    path('admin-panel/table/<str:table_name>/delete/<int:record_id>/', admin_views.admin_delete_record, name='admin_delete_record'),

    path('', views.login, name="login"),
    path('register/', views.register, name="register"),
    path('home/', views.home, name="home"),
    path('logout/', views.logout, name="logout"),
    path('checkout/', views.checkout, name="checkout"),
    path('payment/', views.payment, name="payment"),
    path('payment-success/', views.payment_success, name="payment_success"),
    path('order-success/', views.order_success, name="order_success"),
    path('order/<int:order_id>/pdf/', views.download_order_pdf, name="download_order_pdf"),
    path('my-orders/', views.my_orders, name="my_orders"),
    path('order/<int:order_id>/', views.order_detail, name="order_detail"),
    path('order/<int:order_id>/cancel/', views.cancel_order, name="cancel_order"),
    path('cart/', views.cart_page, name="cart"),
    path('add-to-cart/', views.add_to_cart, name="add_to_cart"),
    path('update-cart/', views.update_cart, name="update_cart"),
    path('remove-item/', views.remove_item, name="remove_item"),
]   