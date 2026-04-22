from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.utils import timezone
from .models import Product, Category, NewsletterSubscriber
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings


def game_list(request):
    products = Product.objects.filter(is_active=True).exclude(category__platform='HARDWARE')
    platform = request.GET.get('platform')
    genre = request.GET.get('genre')
    max_price = request.GET.get('max_price')
    q = request.GET.get('q')
    sort = request.GET.get('sort', 'newest')

    if platform:
        products = products.filter(category__platform=platform)
    if genre:
        products = products.filter(genre=genre)
    if max_price:
        products = products.filter(price__lte=max_price)
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))

    sort_map = {'price_asc': 'price', 'price_desc': '-price', 'name': 'name', 'newest': '-created_at'}
    products = products.order_by(sort_map.get(sort, '-created_at'))
    categories = Category.objects.exclude(platform='HARDWARE')

    return render(request, 'store/game_list.html', {
        'products': products, 'categories': categories,
        'selected_platform': platform, 'selected_genre': genre, 'query': q or '',
    })


def hardware_list(request):
    products = Product.objects.filter(is_active=True, category__platform='HARDWARE')
    return render(request, 'store/hardware_list.html', {'products': products})


def deals(request):
    now = timezone.now()
    products = Product.objects.filter(is_active=True, is_on_sale=True)
    return render(request, 'store/deals.html', {'products': products, 'now': now})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    user_review = None
    if request.user.is_authenticated:
        user_review = product.reviews.filter(user=request.user).first()
    return render(request, 'store/product_detail.html', {
        'product': product, 'related': related, 'user_review': user_review,
    })


@require_POST
def newsletter_signup(request):
    email = request.POST.get('email', '').strip()
    if email:
        sub, created = NewsletterSubscriber.objects.get_or_create(email=email)
        if created:
            try:
                send_mail(
                    subject='Welcome to Evolution Newsletter',
                    message=f'Thanks for subscribing! You will be first to hear about deals and new releases.',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=True,
                )
            except Exception:
                pass
            return JsonResponse({'status': 'ok', 'message': 'Subscribed! Check your inbox.'})
        return JsonResponse({'status': 'exists', 'message': 'Already subscribed.'})
    return JsonResponse({'status': 'error', 'message': 'Invalid email.'})
