from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from .models import Review
from apps.store.models import Product
from .forms import ReviewForm


def review_list(request):
    reviews = Review.objects.select_related('product', 'user').order_by('-created_at')
    avg = reviews.aggregate(avg=Avg('rating'))['avg']
    return render(request, 'reviews/review_list.html', {'reviews': reviews, 'avg_rating': avg})


@login_required
def add_review(request, product_slug):
    product = get_object_or_404(Product, slug=product_slug)

    # Check the user has a delivered order containing this product
    from apps.cart.models import Order, OrderItem
    has_purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__status='delivered',
        product=product
    ).exists()

    if not has_purchased:
        messages.error(request, 'You can only review products from a delivered order.')
        return redirect('store:product_detail', slug=product_slug)

    if Review.objects.filter(product=product, user=request.user).exists():
        messages.info(request, 'You have already reviewed this product.')
        return redirect('store:product_detail', slug=product_slug)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Review submitted!')
            return redirect('store:product_detail', slug=product_slug)
    else:
        form = ReviewForm()
    return render(request, 'reviews/add_review.html', {'form': form, 'product': product})
