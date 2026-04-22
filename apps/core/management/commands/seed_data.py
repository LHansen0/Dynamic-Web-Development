from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from apps.store.models import Category, Product
from apps.reviews.models import Review

CATEGORIES = [
    {'name': 'PC Games',        'platform': 'PC'},
    {'name': 'PS5 Games',       'platform': 'PS5'},
    {'name': 'Xbox Games',      'platform': 'XBOX'},
    {'name': 'Switch Games',    'platform': 'SWITCH'},
    {'name': 'Gaming Hardware', 'platform': 'HARDWARE'},
]

PRODUCTS = [
    {'name': 'Elden Ring',               'category': 'PC Games',        'genre': 'rpg',      'price': '39.99', 'sale_price': '24.99', 'is_on_sale': True,  'stock': 28, 'is_featured': True,  'description': 'A dark fantasy action RPG from FromSoftware and George R.R. Martin. Explore the vast Lands Between, battle fearsome bosses, and uncover the mystery of the shattered Elden Ring. An open-world masterpiece.'},
    {'name': 'Cyberpunk 2077: Ultimate', 'category': 'PC Games',        'genre': 'rpg',      'price': '44.99', 'sale_price': None,    'is_on_sale': False, 'stock': 15, 'is_featured': True,  'description': 'The complete Cyberpunk 2077 experience including the Phantom Liberty expansion. Play as V in the sprawling neon-lit Night City. Massively improved since launch — this is the definitive edition.'},
    {'name': "Baldur's Gate 3",          'category': 'PC Games',        'genre': 'rpg',      'price': '49.99', 'sale_price': None,    'is_on_sale': False, 'stock': 20, 'is_featured': False, 'description': 'The award-winning RPG from Larian Studios. Gather your party and venture into the Forgotten Realms. Deep turn-based combat, fully voiced characters, and branching narrative across hundreds of hours.'},
    {'name': 'Counter-Strike 2',         'category': 'PC Games',        'genre': 'action',   'price': '0.00',  'sale_price': None,    'is_on_sale': False, 'stock': 999,'is_featured': False, 'description': "The world's most popular tactical shooter rebuilt on Source 2. Free to play with updated maps, overhauled smokes, and improved matchmaking."},
    {'name': 'Spider-Man 2',             'category': 'PS5 Games',       'genre': 'action',   'price': '59.99', 'sale_price': '44.99', 'is_on_sale': True,  'stock': 22, 'is_featured': True,  'description': 'Swing through a bigger, better New York as both Peter Parker and Miles Morales. Face Venom in this blockbuster sequel. Stunning PS5 visuals and dual DualSense haptics.'},
    {'name': 'Final Fantasy XVI',        'category': 'PS5 Games',       'genre': 'rpg',      'price': '49.99', 'sale_price': None,    'is_on_sale': False, 'stock': 11, 'is_featured': False, 'description': 'A bold new chapter in the legendary franchise. Set in the dark fantasy world of Valisthea, FFXVI combines real-time combat with a mature story of political intrigue and survival.'},
    {'name': 'Gran Turismo 7',           'category': 'PS5 Games',       'genre': 'racing',   'price': '44.99', 'sale_price': None,    'is_on_sale': False, 'stock': 9,  'is_featured': False, 'description': 'The ultimate driving simulator. Over 400 meticulously detailed cars, iconic circuits worldwide, and a deep career mode. Ray tracing and 4K/60fps on PS5.'},
    {'name': 'Halo Infinite',            'category': 'Xbox Games',      'genre': 'action',   'price': '34.99', 'sale_price': None,    'is_on_sale': False, 'stock': 14, 'is_featured': False, 'description': 'Master Chief returns in the most expansive Halo game to date. Open world campaign, free multiplayer, and Forge mode with unlimited creative possibilities.'},
    {'name': 'Forza Horizon 5',          'category': 'Xbox Games',      'genre': 'racing',   'price': '39.99', 'sale_price': '27.99', 'is_on_sale': True,  'stock': 18, 'is_featured': True,  'description': 'Race through a breathtaking open world set in Mexico. Hundreds of cars, dynamic seasons, and a living world full of events. The most visually impressive racing game on console.'},
    {'name': 'Zelda: Tears of the Kingdom','category':'Switch Games',   'genre': 'action',   'price': '49.99', 'sale_price': None,    'is_on_sale': False, 'stock': 25, 'is_featured': True,  'description': "Link returns to Hyrule in this extraordinary sequel to Breath of the Wild. Build machines, fuse weapons, and explore the skies, surface, and depths. The most creative open-world game ever made."},
    {'name': 'Mario Kart 8 Deluxe',      'category': 'Switch Games',    'genre': 'racing',   'price': '44.99', 'sale_price': None,    'is_on_sale': False, 'stock': 30, 'is_featured': False, 'description': 'The definitive kart racing experience. 96 courses including all Booster Pass tracks, huge character roster, and up to 8-player local wireless.'},
    {'name': 'Evolution Pro PC — RTX 4080','category':'Gaming Hardware', 'genre': 'hardware', 'price':'1799.99','sale_price': None,   'is_on_sale': False, 'stock': 5,  'is_featured': False, 'description': 'Intel Core i7-14700K, NVIDIA RTX 4080 16GB, 32GB DDR5, 2TB NVMe SSD, Windows 11. Runs every current game at 4K ultra. Free delivery and 2-year warranty.'},
    {'name': 'Razer DeathAdder V3 Pro',  'category': 'Gaming Hardware', 'genre': 'hardware', 'price': '89.99', 'sale_price': None,    'is_on_sale': False, 'stock': 18, 'is_featured': False, 'description': "The world's most popular gaming mouse, redesigned. 30,000 DPI, 90-hour battery, HyperSpeed wireless. Ergonomic design approved by esports professionals worldwide."},
    {'name': 'SteelSeries Arctis Nova Pro','category':'Gaming Hardware', 'genre': 'hardware', 'price': '299.99','sale_price': None,   'is_on_sale': False, 'stock': 7,  'is_featured': False, 'description': 'Premium wireless headset with active noise cancellation. Hot-swap batteries, Hi-Res audio, ClearCast Gen 2 mic. Compatible with PC, PS5, and Switch.'},
    {'name': 'LG UltraGear 27" 165Hz',   'category': 'Gaming Hardware', 'genre': 'hardware', 'price': '349.99','sale_price': None,   'is_on_sale': False, 'stock': 4,  'is_featured': False, 'description': 'QHD 165Hz gaming monitor, 1ms response, Nano IPS panel, 98% DCI-P3. G-Sync compatible. Height, tilt, and pivot adjustable.'},
]

REVIEWS = [
    ('Elden Ring',               'Absolute masterpiece',    5, 'One of the best games I have ever played. The open world is breathtaking and every boss fight feels earned.'),
    ('Elden Ring',               'Challenging but worth it', 4, 'Brutally difficult but incredibly rewarding. Stick with it — the sense of achievement is unmatched.'),
    ('Spider-Man 2',             'Best PS5 game so far',    5, 'Insomniac keep outdoing themselves. The Venom story is brilliant and New York feels truly alive.'),
    ("Baldur's Gate 3",          'A genuine masterpiece',   5, '200 hours in and still finding new things. The depth of this RPG is unmatched. Game of the decade.'),
    ('Forza Horizon 5',          'Stunning visuals',        4, 'The best looking racing game I have played. Mexico is a beautiful setting with so much to do.'),
    ('Mario Kart 8 Deluxe',      'Perfect for families',    5, 'My kids and I play this every weekend. So much content with all the DLC tracks included.'),
    ('Razer DeathAdder V3 Pro',  'Worth every penny',       5, 'The wireless performance is flawless. Battery lasts for days and the sensor is incredibly precise.'),
    ('LG UltraGear 27" 165Hz',   'Great monitor',           4, '165Hz makes a real difference in fast games. Colours are vibrant and the stand is solid.'),
]


class Command(BaseCommand):
    help = 'Seed the database with sample Evolution store data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Evolution v2 data...\n')

        sale_ends = timezone.now() + timedelta(days=3)

        cat_map = {}
        for c in CATEGORIES:
            obj, created = Category.objects.get_or_create(name=c['name'], defaults={'platform': c['platform']})
            cat_map[c['name']] = obj
            self.stdout.write(f"  Category: {obj.name} — {'Created' if created else 'Exists'}")

        prod_map = {}
        for p in PRODUCTS:
            obj, created = Product.objects.get_or_create(
                name=p['name'],
                defaults={
                    'category':    cat_map[p['category']],
                    'genre':       p['genre'],
                    'price':       p['price'],
                    'sale_price':  p['sale_price'],
                    'is_on_sale':  p['is_on_sale'],
                    'sale_ends':   sale_ends if p['is_on_sale'] else None,
                    'stock':       p['stock'],
                    'is_featured': p['is_featured'],
                    'description': p['description'],
                    'is_active':   True,
                }
            )
            prod_map[p['name']] = obj
            self.stdout.write(f"  Product:  {obj.name} — {'Created' if created else 'Exists'}")

        reviewer, created = User.objects.get_or_create(
            username='gamer_demo',
            defaults={'email': 'demo@evolution.com', 'first_name': 'Demo', 'last_name': 'Gamer'}
        )
        if created:
            reviewer.set_password('Demo1234!')
            reviewer.save()
            self.stdout.write('  User: gamer_demo created (Demo1234!)')

        for product_name, title, rating, body in REVIEWS:
            product = prod_map.get(product_name)
            if not product:
                continue
            _, created = Review.objects.get_or_create(
                product=product, user=reviewer,
                defaults={'title': title, 'rating': rating, 'body': body}
            )
            if created:
                self.stdout.write(f'  Review: {product_name} — {rating} stars')

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! {len(PRODUCTS)} products, {len(CATEGORIES)} categories, {len(REVIEWS)} reviews.\n'
            f'Visit http://127.0.0.1:8000/ to see the site.\n'
            f'Demo login: gamer_demo / Demo1234!'
        ))
