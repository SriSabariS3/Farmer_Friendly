from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone
from accounts.models import User
from .models import Product, Category, Cart, CartItem, Order, OrderItem


def home(request):
    vegetables = Product.objects.filter(product_type='vegetable', is_available=True)[:4]
    fruits = Product.objects.filter(product_type='fruit', is_available=True)[:4]
    agri = Product.objects.filter(product_type='agricultural', is_available=True)[:4]
    return render(request, 'products/home.html', {
        'vegetables': vegetables,
        'fruits': fruits,
        'agri_products': agri,
    })


def product_list(request):
    products = Product.objects.filter(is_available=True)
    product_type = request.GET.get('type')
    category = request.GET.get('category')
    search = request.GET.get('search')

    if product_type:
        products = products.filter(product_type=product_type)
    if category:
        products = products.filter(category__slug=category)
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )

    return render(request, 'products/product_list.html', {
        'products': products,
        'categories': Category.objects.all(),
        'product_type': product_type,
        'search': search or '',
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/product_detail.html', {'product': product})


# ==================== CART ====================

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product')
    return render(request, 'products/cart.html', {'cart': cart, 'items': items})


@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.stock < 1:
        messages.error(request, 'Product is out of stock.')
        return redirect('products:product_list')

    cart, created = Cart.objects.get_or_create(user=request.user)
    item, item_created = CartItem.objects.get_or_create(
        cart=cart, product=product, defaults={'quantity': 1}
    )
    if not item_created:
        item.quantity += 1
        item.save()

    messages.success(request, f'{product.name} added to cart!')
    return redirect(request.GET.get('next', 'products:product_list'))


@login_required
def increase_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.quantity += 1
    item.save()
    return redirect('products:cart')


@login_required
def decrease_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return redirect('products:cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    name = item.product.name
    item.delete()
    messages.info(request, f'{name} removed from cart.')
    return redirect('products:cart')


@login_required
def clear_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart.items.all().delete()
    messages.info(request, 'Cart cleared!')
    return redirect('products:cart')


# ==================== CHECKOUT ====================

@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product')

    if not items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('products:cart')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')
        delivery_method = request.POST.get('delivery_method', 'home')
        delivery_date = request.POST.get('delivery_date', '')
        delivery_notes = request.POST.get('delivery_notes', '')

        if not all([full_name, email, phone, address, payment_method]):
            messages.error(request, 'Please fill all fields.')
        else:
            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                payment_method=payment_method,
                delivery_method=delivery_method,
                delivery_date=delivery_date,
                delivery_notes=delivery_notes,
                total_amount=cart.total_price,
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    seller=item.product.seller,
                    product_name=item.product.name,
                    price=item.product.price,
                    quantity=item.quantity,
                )
                item.product.stock -= item.quantity
                item.product.save()

            cart.items.all().delete()
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('products:order_success', pk=order.pk)

    return render(request, 'products/checkout.html', {'cart': cart, 'items': items})


@login_required
def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'products/order_success.html', {'order': order})


# ==================== FARMER DASHBOARD / ADMIN ====================

@login_required
def farmer_dashboard(request):
    if request.user.role != 'farmer':
        messages.error(request, 'Access denied. Farmers only.')
        return redirect('products:home')

    products = Product.objects.filter(seller=request.user)
    # Orders containing this farmer's products
    order_items = OrderItem.objects.filter(seller=request.user).select_related('order', 'product')
    orders_map = {}
    for oi in order_items:
        orders_map.setdefault(oi.order.id, {'order': oi.order, 'items': []})['items'].append(oi)
    orders = [v['order'] for v in orders_map.values()]

    return render(request, 'products/farmer_dashboard.html', {
        'products': products,
        'product_count': products.count(),
        'total_stock': products.aggregate(Sum('stock'))['stock__sum'] or 0,
        'delivery_orders': orders,
    })


@login_required
def farmer_add_product(request):
    if request.user.role != 'farmer':
        return redirect('products:home')

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        if name and price:
            Product.objects.create(
                seller=request.user,
                name=name,
                description=request.POST.get('description', ''),
                price=price,
                unit=request.POST.get('unit', 'PER KG'),
                stock=int(request.POST.get('stock', 1)),
                product_type=request.POST.get('product_type', 'vegetable'),
                image=request.FILES.get('image'),
            )
            messages.success(request, 'Product added successfully!')
            return redirect('products:farmer_dashboard')

    return render(request, 'products/farmer_add_product.html')


@login_required
def farmer_edit_product(request, pk):
    if request.user.role != 'farmer':
        return redirect('products:home')

    product = get_object_or_404(Product, pk=pk, seller=request.user)

    if request.method == 'POST':
        product.name = request.POST.get('name', product.name)
        product.description = request.POST.get('description', product.description)
        product.price = request.POST.get('price', product.price)
        product.unit = request.POST.get('unit', product.unit)
        product.stock = int(request.POST.get('stock', product.stock))
        product.product_type = request.POST.get('product_type', product.product_type)
        product.is_available = 'is_available' in request.POST
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        messages.success(request, 'Product updated!')
        return redirect('products:farmer_dashboard')

    return render(request, 'products/farmer_edit_product.html', {'product': product})


@login_required
def farmer_delete_product(request, pk):
    if request.user.role != 'farmer':
        return redirect('products:home')

    product = get_object_or_404(Product, pk=pk, seller=request.user)
    product.delete()
    messages.success(request, 'Product deleted!')
    return redirect('products:farmer_dashboard')


# ==================== SELLER DASHBOARD / ADMIN ====================

@login_required
def seller_dashboard(request):
    if request.user.role != 'seller':
        messages.error(request, 'Access denied. Sellers only.')
        return redirect('products:home')

    products = Product.objects.filter(seller=request.user)
    order_items = OrderItem.objects.filter(seller=request.user).select_related('order', 'product')
    orders_map = {}
    for oi in order_items:
        orders_map.setdefault(oi.order.id, {'order': oi.order, 'items': []})['items'].append(oi)
    orders = [v['order'] for v in orders_map.values()]

    return render(request, 'products/seller_dashboard.html', {
        'products': products,
        'product_count': products.count(),
        'delivery_orders': orders,
    })


@login_required
def seller_add_product(request):
    if request.user.role != 'seller':
        return redirect('products:home')

    if request.method == 'POST':
        Product.objects.create(
            seller=request.user,
            name=request.POST.get('name'),
            description=request.POST.get('description', ''),
            price=request.POST.get('price'),
            unit=request.POST.get('unit', 'PER UNIT'),
            stock=int(request.POST.get('stock', 1)),
            product_type='agricultural',
            image=request.FILES.get('image'),
        )
        messages.success(request, 'Product added!')
        return redirect('products:seller_dashboard')

    return render(request, 'products/seller_add_product.html')


@login_required
def seller_edit_product(request, pk):
    if request.user.role != 'seller':
        return redirect('products:home')

    product = get_object_or_404(Product, pk=pk, seller=request.user)

    if request.method == 'POST':
        product.name = request.POST.get('name', product.name)
        product.description = request.POST.get('description', product.description)
        product.price = request.POST.get('price', product.price)
        product.unit = request.POST.get('unit', product.unit)
        product.stock = int(request.POST.get('stock', product.stock))
        product.is_available = 'is_available' in request.POST
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        messages.success(request, 'Product updated!')
        return redirect('products:seller_dashboard')

    return render(request, 'products/seller_edit_product.html', {'product': product})


@login_required
def seller_delete_product(request, pk):
    if request.user.role != 'seller':
        return redirect('products:home')

    product = get_object_or_404(Product, pk=pk, seller=request.user)
    product.delete()
    messages.success(request, 'Product deleted!')
    return redirect('products:seller_dashboard')


# ==================== MANAGER DASHBOARD / ADMIN ====================

@login_required
def manager_dashboard(request):
    if request.user.role != 'manager' and not request.user.is_superuser:
        messages.error(request, 'Access denied. Managers only.')
        return redirect('products:home')

    users = User.objects.all().order_by('-date_joined')
    products = Product.objects.all().select_related('seller')
    orders = Order.objects.all().prefetch_related('items')

    return render(request, 'products/manager_dashboard.html', {
        'users': users,
        'products': products,
        'orders': orders,
        'user_count': users.count(),
        'product_count': products.count(),
        'order_count': orders.count(),
        'total_revenue': orders.filter(status='delivered')
                              .aggregate(Sum('total_amount'))['total_amount__sum'] or 0,
    })


@login_required
def manager_edit_user(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    user_obj = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        user_obj.first_name = request.POST.get('first_name', user_obj.first_name)
        user_obj.last_name = request.POST.get('last_name', user_obj.last_name)
        user_obj.email = request.POST.get('email', user_obj.email)
        user_obj.phone = request.POST.get('phone', user_obj.phone)
        user_obj.address = request.POST.get('address', user_obj.address)
        user_obj.role = request.POST.get('role', user_obj.role)
        user_obj.is_verified = 'is_verified' in request.POST
        user_obj.save()
        messages.success(request, 'User updated!')
        return redirect('products:manager_dashboard')

    return render(request, 'products/manager_edit_user.html', {'edit_user': user_obj})


@login_required
def manager_add_user(request):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role', 'customer')
        if username and email and password:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
            else:
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=request.POST.get('first_name', ''),
                    last_name=request.POST.get('last_name', ''),
                    phone=request.POST.get('phone', ''),
                    address=request.POST.get('address', ''),
                    role=role,
                    is_verified=True,
                )
                messages.success(request, 'User created!')
                return redirect('products:manager_dashboard')

    return render(request, 'products/manager_add_user.html')


@login_required
def manager_delete_user(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    user_obj = get_object_or_404(User, pk=pk)
    if user_obj == request.user:
        messages.error(request, 'Cannot delete yourself.')
    else:
        user_obj.delete()
        messages.success(request, 'User deleted!')
    return redirect('products:manager_dashboard')


@login_required
def manager_toggle_user_active(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    user_obj = get_object_or_404(User, pk=pk)
    user_obj.is_active = not user_obj.is_active
    user_obj.save()
    messages.success(request, f'User {"activated" if user_obj.is_active else "deactivated"}.')
    return redirect('products:manager_dashboard')


@login_required
def manager_edit_product(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        product.name = request.POST.get('name', product.name)
        product.description = request.POST.get('description', product.description)
        product.price = request.POST.get('price', product.price)
        product.unit = request.POST.get('unit', product.unit)
        product.stock = int(request.POST.get('stock', product.stock))
        product.product_type = request.POST.get('product_type', product.product_type)
        product.is_available = 'is_available' in request.POST
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        messages.success(request, 'Product updated!')
        return redirect('products:manager_dashboard')

    return render(request, 'products/manager_edit_product.html', {'product': product})


@login_required
def manager_toggle_product(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    product = get_object_or_404(Product, pk=pk)
    product.is_available = not product.is_available
    product.save()
    messages.success(request, 'Product availability updated.')
    return redirect('products:manager_dashboard')


@login_required
def manager_delete_product(request, pk):
    if request.user.role != 'manager' and not request.user.is_superuser:
        return redirect('products:home')
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, 'Product deleted!')
    return redirect('products:manager_dashboard')


@login_required
def update_order_status(request, pk):
    if request.user.role not in ('manager', 'farmer', 'seller') and not request.user.is_superuser:
        return redirect('products:home')
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.delivery_notes = request.POST.get('delivery_notes', order.delivery_notes)
            order.save()
            messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}.')
    return redirect(request.META.get('HTTP_REFERER', 'products:home'))