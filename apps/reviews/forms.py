from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'title', 'body')
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} stars') for i in range(1, 6)]),
            'title': forms.TextInput(attrs={'placeholder': 'Summarise your review'}),
            'body': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us more...'}),
        }
