from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    PLATFORM_CHOICES = [
        ('PC', 'PC'), ('PS5', 'PlayStation 5'),
        ('XBOX', 'Xbox Series X'), ('SWITCH', 'Nintendo Switch'),
        ('HARDWARE', 'Hardware'),
    ]
    name = models.CharField(max_length=100)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, blank=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    GENRE_CHOICES = [
        ('action', 'Action'), ('rpg', 'RPG'), ('sports', 'Sports'),
        ('strategy', 'Strategy'), ('horror', 'Horror'),
        ('racing', 'Racing'), ('hardware', 'Hardware'),
    ]
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    sale_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, blank=True)
    image = models.ImageField(upload_to='products/', blank=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_on_sale = models.BooleanField(default=False)
    sale_ends = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def current_price(self):
        return self.sale_price if self.is_on_sale and self.sale_price else self.price

    @property
    def discount_percent(self):
        if self.is_on_sale and self.sale_price:
            return int(((self.price - self.sale_price) / self.price) * 100)
        return 0

    @property
    def stock_status(self):
        if self.stock == 0:
            return 'out'
        elif self.stock <= 5:
            return 'low'
        return 'in'

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return None

    def __str__(self):
        return self.name


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.email
