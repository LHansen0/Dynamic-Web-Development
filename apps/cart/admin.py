from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'subtotal')
    can_delete = False

    def subtotal(self, obj):
        return f'£{obj.subtotal:.2f}'
    subtotal.short_description = 'Subtotal'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_ref', 'full_name', 'email', 'total_display', 'status_badge', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('full_name', 'email')
    readonly_fields = ('created_at', 'user', 'full_name', 'email', 'address', 'postcode', 'total', 'stripe_payment_intent')
    ordering = ('-created_at',)
    inlines = [OrderItemInline]
    fieldsets = (
        ('Customer', {'fields': ('user', 'full_name', 'email', 'address', 'postcode')}),
        ('Order', {'fields': ('total', 'status', 'stripe_payment_intent', 'created_at')}),
    )

    def order_ref(self, obj):
        return f'#{obj.id:04d}'
    order_ref.short_description = 'Order'

    def total_display(self, obj):
        return f'£{obj.total:.2f}'
    total_display.short_description = 'Total'

    def status_badge(self, obj):
        colours = {
            'pending': ('#854F0B','#FAC775'), 'processing': ('#185FA5','#B5D4F4'),
            'dispatched': ('#534AB7','#CECBF6'), 'delivered': ('#0F6E56','#9FE1CB'),
            'cancelled': ('#A32D2D','#F7C1C1'),
        }
        bg, fg = colours.get(obj.status, ('#444','#fff'))
        return format_html('<span style="background:{};color:{};padding:2px 10px;border-radius:99px;font-size:12px;font-weight:600">{}</span>', bg, fg, obj.get_status_display())
    status_badge.short_description = 'Status'

    def has_add_permission(self, request):
        return False
