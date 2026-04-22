from decimal import Decimal
from apps.store.models import Product

CART_SESSION_KEY = 'evolution_cart'


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.setdefault(CART_SESSION_KEY, {})

    def add(self, product, quantity=1, override=False):
        pid = str(product.id)
        if pid not in self.cart:
            self.cart[pid] = {'quantity': 0, 'price': str(product.current_price)}
        if override:
            self.cart[pid]['quantity'] = quantity
        else:
            self.cart[pid]['quantity'] += quantity
        self._save()

    def remove(self, product):
        pid = str(product.id)
        if pid in self.cart:
            del self.cart[pid]
            self._save()

    def set_quantity(self, product, quantity):
        pid = str(product.id)
        if pid in self.cart:
            if quantity <= 0:
                self.remove(product)
            else:
                self.cart[pid]['quantity'] = quantity
                self._save()

    def _save(self):
        self.session.modified = True

    def clear(self):
        del self.session[CART_SESSION_KEY]
        self.session.modified = True

    @property
    def total_items(self):
        return sum(item['quantity'] for item in self.cart.values())

    @property
    def total_price(self):
        return sum(
            Decimal(item['price']) * item['quantity']
            for item in self.cart.values()
        )

    def get_items(self):
        ids = list(self.cart.keys())
        products = Product.objects.filter(id__in=ids)
        items = []
        for product in products:
            entry = self.cart[str(product.id)]
            items.append({
                'product': product,
                'quantity': entry['quantity'],
                'subtotal': Decimal(entry['price']) * entry['quantity'],
            })
        return items

    def __len__(self):
        return self.total_items
