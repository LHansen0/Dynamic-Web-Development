from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.views.generic import TemplateView

def test_404(request):
    return render(request, '404.html', status=404)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('store/', include('apps.store.urls')),
    path('cart/', include('apps.cart.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('reviews/', include('apps.reviews.urls')),
    path('', include('apps.pages.urls')),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    path('test_404/', test_404),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = 'Evolution Admin'
admin.site.site_title = 'Evolution'
admin.site.index_title = 'Dashboard'

def handler404(request, exception):
    return render(request, '404.html', status=404)

