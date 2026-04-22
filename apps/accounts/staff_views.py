from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from apps.store.models import Product, Category
from apps.cart.models import Order
from apps.reviews.models import Review
from .staff_forms import ProductForm


@staff_member_required(login_url='/accounts/login/')
def staff_dashboard(request):
    today = timezone.now().date()
    stats = {
        'total_orders':    Order.objects.count(),
        'orders_today':    Order.objects.filter(created_at__date=today).count(),
        'pending_orders':  Order.objects.filter(status='pending').count(),
        'total_revenue':   Order.objects.aggregate(t=Sum('total'))['t'] or 0,
        'total_products':  Product.objects.filter(is_active=True).count(),
        'low_stock':       Product.objects.filter(stock__lte=5, stock__gt=0).count(),
        'out_of_stock':    Product.objects.filter(stock=0, is_active=True).count(),
        'total_reviews':   Review.objects.count(),
    }
    recent_orders   = Order.objects.select_related('user').order_by('-created_at')[:8]
    low_stock_items = Product.objects.filter(stock__lte=5, is_active=True).order_by('stock')[:6]
    return render(request, 'accounts/staff/dashboard.html', {
        'stats': stats,
        'recent_orders': recent_orders,
        'low_stock_items': low_stock_items,
    })


@staff_member_required(login_url='/accounts/login/')
def staff_products(request):
    products = Product.objects.select_related('category').order_by('-created_at')
    q = request.GET.get('q')
    if q:
        products = products.filter(name__icontains=q)
    category = request.GET.get('category')
    if category:
        products = products.filter(category__id=category)
    categories = Category.objects.all()
    return render(request, 'accounts/staff/products.html', {
        'products': products,
        'categories': categories,
        'selected_category': category,
        'query': q or '',
    })


@staff_member_required(login_url='/accounts/login/')
def staff_product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully.')
            return redirect('accounts:staff_products')
    else:
        form = ProductForm()
    return render(request, 'accounts/staff/product_form.html', {
        'form': form, 'action': 'Add product',
    })


@staff_member_required(login_url='/accounts/login/')
def staff_product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'{product.name} updated.')
            return redirect('accounts:staff_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'accounts/staff/product_form.html', {
        'form': form, 'action': f'Edit — {product.name}', 'product': product,
    })


@staff_member_required(login_url='/accounts/login/')
def staff_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, f'{product.name} deleted.')
        return redirect('accounts:staff_products')
    return render(request, 'accounts/staff/product_confirm_delete.html', {'product': product})


@staff_member_required(login_url='/accounts/login/')
def staff_orders(request):
    orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    return render(request, 'accounts/staff/orders.html', {
        'orders': orders, 'selected_status': status,
        'status_choices': Order.STATUS_CHOICES,
    })


@staff_member_required(login_url='/accounts/login/')
def staff_order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            old_status = order.status
            order.status = new_status
            order.save()
            # Restore stock if cancelling
            if new_status == 'cancelled' and old_status != 'cancelled':
                for item in order.items.all():
                    if item.product:
                        item.product.stock += item.quantity
                        item.product.save()
                messages.success(request, f'Order #{order.id} cancelled — stock restored.')
            else:
                messages.success(request, f'Order #{order.id} updated to {order.get_status_display()}.')
            return redirect('accounts:staff_order_detail', pk=pk)
    return render(request, 'accounts/staff/order_detail.html', {
        'order': order, 'status_choices': Order.STATUS_CHOICES,
    })


@staff_member_required(login_url='/accounts/login/')
def staff_stock_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        new_stock = request.POST.get('stock', '').strip()
        try:
            product.stock = int(new_stock)
            product.save()
            messages.success(request, f'{product.name} stock updated to {product.stock}.')
        except ValueError:
            messages.error(request, 'Invalid stock value.')
    return redirect('accounts:staff_products')