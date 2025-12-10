import uuid
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group, User
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    CheckoutForm,
    PasswordResetForm,
    PasswordResetRequestForm,
    ProductForm,
    RegistrationForm,
    ReviewForm,
    StoreForm,
)
from .models import Order, OrderItem, PasswordResetToken, Product, Review, Store


def home(request):
    stores = Store.objects.all()
    products = Product.objects.select_related("store").all()
    return render(request, "home.html", {"stores": stores, "products": products})


def register_view(request):
    """
    Pseudocode:
    - Show registration form with role choice.
    - On POST, validate form, create user, assign to group, login, redirect.
    """
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data["role"]
            group_name = "Vendors" if role == "vendor" else "Buyers"
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)
            login(request, user)
            if role == "vendor":
                return redirect("vendor_dashboard")
            return redirect("home")
    else:
        form = RegistrationForm()
    return render(request, "register.html", {"form": form})


def login_view(request):
    """
    Pseudocode:
    - Use Django AuthenticationForm.
    - On POST, authenticate and log in then redirect home.
    """
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "login.html", {"form": form})


@login_required
def vendor_dashboard(request):
    if not request.user.groups.filter(name="Vendors").exists():
        return redirect("home")
    stores = Store.objects.filter(owner=request.user)
    return render(request, "vendor/dashboard.html", {"stores": stores})


@login_required
def store_create(request):
    if not request.user.has_perm("shop.add_store"):
        return redirect("home")
    if request.method == "POST":
        form = StoreForm(request.POST)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = request.user
            store.save()
            return redirect("vendor_dashboard")
    else:
        form = StoreForm()
    return render(request, "vendor/store_form.html", {"form": form, "action": "Create"})


@login_required
def store_edit(request, pk):
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if not request.user.has_perm("shop.change_store"):
        return redirect("home")
    if request.method == "POST":
        form = StoreForm(request.POST, instance=store)
        if form.is_valid():
            form.save()
            return redirect("vendor_dashboard")
    else:
        form = StoreForm(instance=store)
    return render(request, "vendor/store_form.html", {"form": form, "action": "Edit"})


@login_required
def store_delete(request, pk):
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.user.has_perm("shop.delete_store"):
        store.delete()
    return redirect("vendor_dashboard")


@login_required
def product_create(request, store_id):
    store = get_object_or_404(Store, pk=store_id, owner=request.user)
    if not request.user.has_perm("shop.add_product"):
        return redirect("home")
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            return redirect("vendor_dashboard")
    else:
        form = ProductForm()
    return render(
        request,
        "vendor/product_form.html",
        {"form": form, "store": store, "action": "Add"},
    )


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if not request.user.has_perm("shop.change_product"):
        return redirect("home")
    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect("vendor_dashboard")
    else:
        form = ProductForm(instance=product)
    return render(
        request,
        "vendor/product_form.html",
        {"form": form, "store": product.store, "action": "Edit"},
    )


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    if request.user.has_perm("shop.delete_product"):
        product.delete()
    return redirect("vendor_dashboard")


def product_list(request):
    products = Product.objects.select_related("store").all()
    return render(request, "products/list.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.select_related("user").all()
    form = ReviewForm()
    return render(
        request,
        "products/detail.html",
        {"product": product, "reviews": reviews, "review_form": form},
    )


@login_required
def submit_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if not request.user.groups.filter(name="Buyers").exists():
        return redirect("product_detail", pk=pk)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.product = product
        purchased = OrderItem.objects.filter(
            order__buyer=request.user, product=product
        ).exists()
        review.verified = purchased
        review.save()
    return redirect("product_detail", pk=pk)


def _get_cart(session):
    return session.get("cart", {})


def cart_view(request):
    cart = _get_cart(request.session)
    products = Product.objects.filter(id__in=cart.keys())
    items = []
    total = 0
    for product in products:
        qty = cart.get(str(product.id), 0)
        line_total = product.price * qty
        total += line_total
        items.append({"product": product, "quantity": qty, "line_total": line_total})
    return render(request, "cart.html", {"items": items, "total": total})


def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = _get_cart(request.session)
    cart[str(product.id)] = cart.get(str(product.id), 0) + 1
    request.session["cart"] = cart
    return redirect("cart_view")


def remove_from_cart(request, pk):
    cart = _get_cart(request.session)
    cart.pop(str(pk), None)
    request.session["cart"] = cart
    return redirect("cart_view")


@login_required
def checkout(request):
    if not request.user.groups.filter(name="Buyers").exists():
        return redirect("home")
    cart = _get_cart(request.session)
    if not cart:
        messages.info(request, "Your cart is empty.")
        return redirect("cart_view")
    products = Product.objects.filter(id__in=cart.keys())
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.create(
                    buyer=request.user, email=form.cleaned_data["email"]
                )
                for product in products:
                    qty = cart.get(str(product.id), 0)
                    OrderItem.objects.create(
                        order=order, product=product, quantity=qty, price=product.price
                    )
                # send invoice email
                send_mail(
                    subject="Your invoice",
                    message=f"Thank you for your order #{order.id}. Total: {order.total_amount}",
                    from_email=None,
                    recipient_list=[order.email],
                )
                request.session["cart"] = {}
                return redirect("order_success", order_id=order.id)
    else:
        form = CheckoutForm(initial={"email": request.user.email})
    items = []
    total = 0
    for product in products:
        qty = cart.get(str(product.id), 0)
        line_total = product.price * qty
        total += line_total
        items.append({"product": product, "quantity": qty, "line_total": line_total})
    return render(
        request,
        "checkout.html",
        {"form": form, "items": items, "total": total},
    )


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, buyer=request.user)
    return render(request, "order_success.html", {"order": order})


def password_reset_request(request):
    """
    Pseudocode:
    - Accept email, look up user.
    - Create token with expiry, email reset link.
    """
    if request.method == "POST":
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            user = User.objects.filter(email=email).first()
            if user:
                token_value = uuid.uuid4().hex
                expiry = timezone.now() + timedelta(hours=1)
                PasswordResetToken.objects.create(
                    user=user, token=token_value, expires_at=expiry
                )
                reset_link = request.build_absolute_uri(
                    reverse("password_reset_confirm", args=[token_value])
                )
                send_mail(
                    subject="Password reset",
                    message=f"Reset your password here: {reset_link}",
                    from_email=None,
                    recipient_list=[email],
                )
            messages.info(
                request, "If the email exists, a reset link has been sent."
            )
            return redirect("login")
    else:
        form = PasswordResetRequestForm()
    return render(request, "password_reset_request.html", {"form": form})


def password_reset_confirm(request, token):
    """
    Pseudocode:
    - Validate token (exists, not used, not expired).
    - If valid and POST passwords match, set user password, mark token used.
    """
    token_obj = PasswordResetToken.objects.filter(token=token).first()
    if not token_obj or not token_obj.is_valid():
        messages.error(request, "Invalid or expired token.")
        return redirect("password_reset_request")
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user = token_obj.user
            user.set_password(form.cleaned_data["new_password1"])
            user.save()
            token_obj.used = True
            token_obj.save()
            messages.success(request, "Password reset successful. Please log in.")
            return redirect("login")
    else:
        form = PasswordResetForm()
    return render(request, "password_reset_form.html", {"form": form})
