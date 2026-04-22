from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from apps.cart.models import Order


class OrderInline(admin.TabularInline):
    model = Order
    extra = 0
    readonly_fields = ('order_link', 'total', 'status', 'created_at')
    fields = ('order_link', 'total', 'status', 'created_at')
    can_delete = False

    def order_link(self, obj):
        return format_html('<a href="/admin/cart/order/{}/change/">#{:04d}</a>', obj.id, obj.id)
    order_link.short_description = 'Order'

    def has_add_permission(self, request, obj=None):
        return False


admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'order_count', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    inlines = UserAdmin.inlines + (OrderInline,)

    def order_count(self, obj):
        count = obj.order_set.count()
        if count == 0:
            return '—'
        return format_html('<a href="/admin/cart/order/?user__id__exact={}">{} order{}</a>', obj.id, count, 's' if count != 1 else '')
    order_count.short_description = 'Orders'
