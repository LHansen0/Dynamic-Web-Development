from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. John Smith',
            'autocomplete': 'name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'placeholder': 'e.g. john@gmail.com',
            'autocomplete': 'email',
        })
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. 07700 900000 (optional)',
            'autocomplete': 'tel',
        })
    )
    address_line1 = forms.CharField(
        max_length=200,
        label='Address line 1',
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. 42 Corporation Street',
            'autocomplete': 'address-line1',
        })
    )
    address_line2 = forms.CharField(
        max_length=200,
        label='Address line 2',
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Flat, suite, floor (optional)',
            'autocomplete': 'address-line2',
        })
    )
    city = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Birmingham',
            'autocomplete': 'address-level2',
        })
    )
    postcode = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. B4 6QA',
            'autocomplete': 'postal-code',
        })
    )

    def clean_postcode(self):
        postcode = self.cleaned_data['postcode'].strip().upper()
        import re
        pattern = r'^[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}$'
        if not re.match(pattern, postcode):
            raise forms.ValidationError('Enter a valid UK postcode, e.g. B4 6QA')
        return postcode

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if len(name.split()) < 2:
            raise forms.ValidationError('Please enter your first and last name.')
        return name

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            import re
            cleaned = re.sub(r'[\s\-\(\)]', '', phone)
            if not re.match(r'^(\+44|0)\d{9,10}$', cleaned):
                raise forms.ValidationError('Enter a valid UK phone number.')
        return phone