from django.contrib import admin
from django.utils.html import format_html
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'star_rating', 'title', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'product__name', 'title')
    readonly_fields = ('product', 'user', 'created_at')

    def star_rating(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        colour = '#f5c518' if obj.rating >= 4 else '#FAC775' if obj.rating == 3 else '#f7c1c1'
        return format_html('<span style="color:{}">{}</span>', colour, stars)
    star_rating.short_description = 'Rating'

    def has_add_permission(self, request):
        return False
