from django import forms
from django.utils.text import slugify
from apps.store.models import Product, Category


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'genre', 'description',
            'price', 'sale_price', 'stock',
            'image', 'is_featured', 'is_on_sale', 'is_active',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            base = slugify(instance.name)
            slug = base
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
                slug = f'{base}-{counter}'
                counter += 1
            instance.slug = slug
        if commit:
            instance.save()
        return instance