from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/increase/<int:item_id>/', views.increase_quantity, name='increase_quantity'),
    path('cart/decrease/<int:item_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),

    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/success/<int:pk>/', views.order_success, name='order_success'),
    path('order/<int:pk>/status/', views.update_order_status, name='update_order_status'),

    # Farmer Admin Portal
    path('farmer-admin/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer-admin/add/', views.farmer_add_product, name='farmer_add_product'),
    path('farmer-admin/edit/<int:pk>/', views.farmer_edit_product, name='farmer_edit_product'),
    path('farmer-admin/delete/<int:pk>/', views.farmer_delete_product, name='farmer_delete_product'),

    # Seller Admin Portal
    path('seller-admin/', views.seller_dashboard, name='seller_dashboard'),
    path('seller-admin/add/', views.seller_add_product, name='seller_add_product'),
    path('seller-admin/edit/<int:pk>/', views.seller_edit_product, name='seller_edit_product'),
    path('seller-admin/delete/<int:pk>/', views.seller_delete_product, name='seller_delete_product'),

    # Manager Admin Portal
    path('manager-admin/', views.manager_dashboard, name='manager_dashboard'),
    path('manager-admin/user/add/', views.manager_add_user, name='manager_add_user'),
    path('manager-admin/user/edit/<int:pk>/', views.manager_edit_user, name='manager_edit_user'),
    path('manager-admin/user/delete/<int:pk>/', views.manager_delete_user, name='manager_delete_user'),
    path('manager-admin/user/toggle/<int:pk>/', views.manager_toggle_user_active, name='manager_toggle_user_active'),
    path('manager-admin/product/edit/<int:pk>/', views.manager_edit_product, name='manager_edit_product'),
    path('manager-admin/product/toggle/<int:pk>/', views.manager_toggle_product, name='manager_toggle_product'),
    path('manager-admin/product/delete/<int:pk>/', views.manager_delete_product, name='manager_delete_product'),
]