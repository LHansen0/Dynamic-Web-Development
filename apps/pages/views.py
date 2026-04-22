from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    subject = forms.CharField(max_length=200)
    message = forms.CharField(widget=forms.Textarea(attrs={'rows': 5}))


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                send_mail(
                    subject=f'Evolution Contact: {d["subject"]}',
                    message=f'From: {d["name"]} <{d["email"]}>\n\n{d["message"]}',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.EMAIL_HOST_USER or 'admin@evolution.com'],
                    fail_silently=True,
                )
            except Exception:
                pass
            messages.success(request, 'Message sent! We will get back to you within 24 hours.')
            return render(request, 'pages/contact.html', {'form': ContactForm(), 'sent': True})
    else:
        form = ContactForm()
    return render(request, 'pages/contact.html', {'form': form})


def faq(request):
    return render(request, 'pages/faq.html')


def privacy(request):
    return render(request, 'pages/privacy.html')


def terms(request):
    return render(request, 'pages/terms.html')
