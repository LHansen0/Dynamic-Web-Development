import json
import stripe
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from apps.store.models import Product
from .cart import Cart
from .forms import CheckoutForm
from .models import Order, OrderItem

stripe.api_key = settings.STRIPE_SECRET_KEY


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    data = json.loads(request.body) if request.content_type == 'application/json' else {}
    quantity = int(data.get('quantity', 1))

    # Check current cart quantity for this product
    pid = str(product.id)
    current_in_cart = cart.cart.get(pid, {}).get('quantity', 0)
    requested_total = current_in_cart + quantity

    if product.stock == 0:
        return JsonResponse({'error': 'This product is out of stock.', 'cart_count': cart.total_items}, status=400)

    if requested_total > product.stock:
        return JsonResponse({
            'error': f'Only {product.stock} in stock. You already have {current_in_cart} in your cart.',
            'cart_count': cart.total_items
        }, status=400)

    cart.add(product, quantity=quantity)
    return JsonResponse({'cart_count': cart.total_items, 'message': f'{product.name} added'})


@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            cart.remove(product)
        elif quantity > product.stock:
            messages.warning(request, f'Only {product.stock} available in stock.')
            cart.set_quantity(product, product.stock)
        else:
            cart.set_quantity(product, quantity)
    except ValueError:
        pass
    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart})


def checkout(request):
    cart = Cart(request)
    if not cart.total_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('store:game_list')
    if not request.user.is_authenticated:
        messages.info(request, 'Please sign in to continue with your order.')
        return redirect(f'/accounts/login/?next=/cart/checkout/')
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            request.session['checkout_data'] = form.cleaned_data
            return redirect('cart:payment')
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {'full_name': request.user.get_full_name(), 'email': request.user.email}
        form = CheckoutForm(initial=initial)
    return render(request, 'cart/checkout.html', {'cart': cart, 'form': form})


def payment(request):
    cart = Cart(request)
    if not cart.total_items:
        return redirect('cart:cart_detail')
    checkout_data = request.session.get('checkout_data', {})
    if not checkout_data:
        return redirect('cart:checkout')

    amount_pence = int(cart.total_price * 100)

    if request.method == 'POST':
        payment_intent_id = request.POST.get('payment_intent_id', '')
        try:
            if settings.STRIPE_SECRET_KEY:
                intent = stripe.PaymentIntent.retrieve(payment_intent_id)
                if intent.status != 'succeeded':
                    messages.error(request, 'Payment was not completed. Please try again.')
                    return redirect('cart:payment')
        except Exception:
            pass

        order = Order.objects.create(
            full_name=checkout_data.get('full_name', ''),
            email=checkout_data.get('email', ''),
            address=f"{checkout_data.get('address_line1', '')}\n{checkout_data.get('address_line2', '')}\n{checkout_data.get('city', '')}".strip(),
            postcode=checkout_data.get('postcode', ''),
            total=cart.total_price,
            status='processing',
            stripe_payment_intent=payment_intent_id,
            user=request.user if request.user.is_authenticated else None,
        )
        for item in cart.get_items():
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].current_price,
            )
            item['product'].stock = max(0, item['product'].stock - item['quantity'])
            item['product'].save()

        try:
            html_message = render_to_string('cart/email_confirmation.html', {'order': order})
            send_mail(
                subject=f'Evolution — Order #{order.id} Confirmed',
                message=f'Thank you {order.full_name}. Your order #{order.id} for £{order.total} has been confirmed.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[order.email],
                html_message=html_message,
                fail_silently=True,
            )
        except Exception:
            pass

        cart.clear()
        del request.session['checkout_data']
        return redirect('cart:order_confirmed', order_id=order.id)

    # Create Stripe PaymentIntent
    client_secret = ''
    if settings.STRIPE_SECRET_KEY:
        try:
            intent = stripe.PaymentIntent.create(
                amount=amount_pence,
                currency='gbp',
                metadata={'integration_check': 'accept_a_payment'},
            )
            client_secret = intent.client_secret
        except Exception:
            pass

    return render(request, 'cart/payment.html', {
        'cart': cart,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'client_secret': client_secret,
        'amount': cart.total_price,
    })


def order_confirmed(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    # IDOR protection — only the owner or staff can view this order
    if order.user != request.user and not request.user.is_staff:
        if order.email != getattr(request.user, 'email', None):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
    return render(request, 'cart/order_confirmed.html', {'order': order})


def order_tracking(request):
    order = None
    orders = None
    error = None
    current_step = 0

    step_map = {
        'pending': 1, 'processing': 2,
        'dispatched': 3, 'delivered': 4, 'cancelled': 0,
    }

    if request.user.is_authenticated:
        # Show all orders for logged-in users
        orders = Order.objects.filter(user=request.user).order_by('-created_at')

        # If a specific order is requested via GET
        order_id = request.GET.get('order_id', '').strip()
        if order_id:
            try:
                order = orders.get(id=int(order_id))
                current_step = step_map.get(order.status, 1)
            except (Order.DoesNotExist, ValueError):
                error = 'Order not found in your account.'
    else:
        # Guest — POST form only
        if request.method == 'POST':
            order_id = request.POST.get('order_id', '').strip()
            email = request.POST.get('email', '').strip()
            if order_id and email:
                try:
                    order = Order.objects.get(id=int(order_id), email__iexact=email)
                    current_step = step_map.get(order.status, 1)
                except (Order.DoesNotExist, ValueError):
                    error = 'No order found with that ID and email address.'

    return render(request, 'cart/order_tracking.html', {
        'order': order,
        'orders': orders,
        'error': error,
        'current_step': current_step,
    })
