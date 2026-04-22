# Evolution Gaming Store v2

## Quick start

```bash
cd evolution_v2
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

## Configure your .env file

Copy `.env.example` to `.env` and fill in your values:

```
SECRET_KEY=any-random-string-here
DEBUG=True
STRIPE_PUBLISHABLE_KEY=pk_test_your_key_here
STRIPE_SECRET_KEY=sk_test_your_key_here
EMAIL_HOST_USER=your.gmail@gmail.com
EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
DEFAULT_FROM_EMAIL=your.gmail@gmail.com
```

Gmail setup: Google Account > Security > 2-Step Verification > App passwords > Create one called "Evolution Django"

Stripe keys: dashboard.stripe.com/test/apikeys

## Run

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data
python manage.py runserver
```

Visit http://127.0.0.1:8000/

Test card: 4242 4242 4242 4242 | Any future date | Any CVV

## 16 pages

| URL | Page |
|-----|------|
| / | Home (Three.js hero, deals, stats) |
| /store/ | Games store (filter, search, AJAX cart) |
| /store/hardware/ | Hardware |
| /store/deals/ | Sale / deals (countdown timer) |
| /store/<slug>/ | Product detail |
| /cart/ | Cart |
| /cart/checkout/ | Checkout |
| /cart/payment/ | Stripe payment |
| /cart/confirmed/<id>/ | Order confirmed + Gmail email |
| /cart/tracking/ | Order tracking |
| /reviews/ | Community reviews |
| /reviews/add/<slug>/ | Write a review |
| /accounts/dashboard/ | My account |
| /about/ | About us (animated timeline) |
| /contact/ | Contact (Gmail SMTP) |
| /faq/ | FAQ (accordion) |
| /privacy/ | Privacy policy (GDPR) |
| /terms/ | Terms & conditions |
