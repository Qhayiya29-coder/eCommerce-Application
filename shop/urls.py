from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    # Home and auth
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # Vendor dashboard and stores
    path("vendor/dashboard/", views.vendor_dashboard, name="vendor_dashboard"),
    path("vendor/store/add/", views.store_create, name="store_create"),
    path("vendor/store/<int:pk>/edit/", views.store_edit, name="store_edit"),
    path("vendor/store/<int:pk>/delete/", views.store_delete, name="store_delete"),

    # Products
    path("vendor/store/<int:store_id>/product/add/", views.product_create, name="product_create"),
    path("vendor/product/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("vendor/product/<int:pk>/delete/", views.product_delete, name="product_delete"),

    # Product browsing and reviews
    path("products/", views.product_list, name="product_list"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("products/<int:pk>/review/", views.submit_review, name="submit_review"),

    # Cart and checkout
    path("cart/", views.cart_view, name="cart_view"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/success/<int:order_id>/", views.order_success, name="order_success"),

    # Password reset
    path("password-reset/", views.password_reset_request, name="password_reset_request"),
    path("password-reset/<str:token>/", views.password_reset_confirm, name="password_reset_confirm"),
]
