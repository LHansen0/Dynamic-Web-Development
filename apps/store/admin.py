from django.contrib import admin
from django.utils.html import format_html
from .models import Product, Category, NewsletterSubscriber


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'platform', 'product_count')
    prepopulated_fields = {'slug': ('name',)}

    def product_count(self, obj):
        return obj.products.filter(is_active=True).count()
    product_count.short_description = 'Active products'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'sale_price', 'stock', 'stock_indicator', 'is_featured', 'is_on_sale', 'is_active')
    list_filter = ('category', 'genre', 'is_featured', 'is_on_sale', 'is_active')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'sale_price', 'stock', 'is_featured', 'is_on_sale', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Product information', {'fields': ('name', 'slug', 'description', 'image')}),
        ('Classification', {'fields': ('category', 'genre')}),
        ('Pricing & stock', {'fields': ('price', 'sale_price', 'stock', 'is_on_sale', 'sale_ends')}),
        ('Visibility', {'fields': ('is_featured', 'is_active')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def stock_indicator(self, obj):
        if obj.stock == 0:
            return format_html('<span style="color:#f7c1c1;font-weight:600">Out</span>')
        elif obj.stock <= 5:
            return format_html('<span style="color:#fac775;font-weight:600">Low</span>')
        return format_html('<span style="color:#9fe1cb;font-weight:600">OK</span>')
    stock_indicator.short_description = 'Stock'


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('email',)
