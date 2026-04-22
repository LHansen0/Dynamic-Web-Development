## Setup
 
### 1. Clone and create virtual environment
 
```bash
python -m venv venv
 
# Windows
venv\Scripts\activate
 
# Mac / Linux
source venv/bin/activate
```
 
### 2. Install dependencies
 
```bash
pip install -r requirements.txt
```
 
### 3. Create your .env file
 
Copy `.env.example` to `.env` and fill in all values:
 
```
SECRET_KEY=any-long-random-string-here
DEBUG=True
STRIPE_PUBLISHABLE_KEY=pk_test_your_key_here
STRIPE_SECRET_KEY=sk_test_your_key_here
EMAIL_HOST_USER=your.gmail@gmail.com
EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
DEFAULT_FROM_EMAIL=your.gmail@gmail.com
GROQ_API_KEY=gsk_your_key_here
```

### 4. Run migrations
 
```bash
python manage.py makemigrations
python manage.py makemigrations accounts
python manage.py migrate
```
 
### 5. Create superuser and seed data
 
```bash
python manage.py createsuperuser
python manage.py seed_data
```
 
Seed data creates 5 categories, 15 products (3 on sale), 8 reviews, and a demo customer account:
 
```
Username: gamer_demo
Password: Demo1234!
```
 
### 6. Run the development server
 
```bash
python manage.py runserver
```
 
Visit `http://127.0.0.1:8000/`
