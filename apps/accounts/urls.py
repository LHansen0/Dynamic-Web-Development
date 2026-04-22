from django.urls import path
from . import views, staff_views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('edit/profile/',     views.edit_profile,   name='edit_profile'),
    path('edit/password/',    views.edit_password,  name='edit_password'),
    path('edit/address/',     views.edit_address,   name='edit_address'),

    # Staff dashboard
    path('staff/',                          staff_views.staff_dashboard,       name='staff_dashboard'),
    path('staff/products/',                 staff_views.staff_products,        name='staff_products'),
    path('staff/products/add/',             staff_views.staff_product_add,     name='staff_product_add'),
    path('staff/products/<int:pk>/edit/',   staff_views.staff_product_edit,    name='staff_product_edit'),
    path('staff/products/<int:pk>/delete/', staff_views.staff_product_delete,  name='staff_product_delete'),
    path('staff/products/<int:pk>/stock/',  staff_views.staff_stock_update,    name='staff_stock_update'),
    path('staff/orders/',                   staff_views.staff_orders,          name='staff_orders'),
    path('staff/orders/<int:pk>/',          staff_views.staff_order_detail,    name='staff_order_detail'),
]
