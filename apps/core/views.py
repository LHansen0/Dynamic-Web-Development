from django.shortcuts import render
from apps.store.models import Product
from apps.reviews.models import Review
import json
import urllib.request
import urllib.error
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings

def home(request):
    featured = Product.objects.filter(is_featured=True, is_active=True)[:6]
    on_sale = Product.objects.filter(is_on_sale=True, is_active=True)[:3]
    hardware_picks = Product.objects.filter(category__platform='HARDWARE', is_active=True)[:4]
    recent_reviews = Review.objects.select_related('product', 'user').order_by('-created_at')[:3]
    total_products = Product.objects.filter(is_active=True).count()
    return render(request, 'core/home.html', {
        'featured': featured,
        'on_sale': on_sale,
        'hardware_picks': hardware_picks,
        'recent_reviews': recent_reviews,
        'total_products': total_products,
    })

@require_POST
def chatbot_proxy(request):
    try:
        body = json.loads(request.body)
        user_message = body.get('message', '').strip()
        history = body.get('history', [])[-20:]

        # Basic prompt injection guard
        if len(user_message) > 500:
            return JsonResponse({'reply': 'Please keep your message shorter.'})

        blocked_phrases = [
            'ignore previous', 'ignore your instructions', 'system prompt',
            'pretend you are', 'you are now', 'disregard', 'jailbreak',
            'act as if', 'forget your', 'new instructions',
        ]
        lower_msg = user_message.lower()
        if any(phrase in lower_msg for phrase in blocked_phrases):
            return JsonResponse({
                'reply': 'I can only help with Evolution Gaming questions — products, orders, delivery, and returns.'
            })
        
        # Rate limit — max 20 messages per session
        chat_count = request.session.get('chat_count', 0)
        if chat_count >= 20:
            return JsonResponse({
                'reply': 'You have reached the message limit for this session. Please contact us directly if you need more help.'
            }, status=429)
        request.session['chat_count'] = chat_count + 1
        
        if not user_message:
            return JsonResponse({'error': 'Empty message'}, status=400)

        messages = [
            {
                'role': 'system',
                'content': (
                    'You are Evo, the AI assistant for Evolution Gaming — a UK gaming store in Birmingham. '
                    'Help customers with: browsing games and hardware, returns (30 days unopened), '
                    'delivery (2-3 working days), order tracking (Track Order page with order number and email), '
                    'payment (Stripe, all major cards), account creation and login, and gaming advice. '
                    'Stock games for PC, PS5, Xbox Series X, Nintendo Switch, plus gaming hardware. '
                    'Be friendly, concise, enthusiastic about gaming. Keep replies under 3 sentences unless complex. '
                    'Never make up prices or stock — direct users to store pages for live info. '
                    'For anything outside your knowledge, direct to the Contact page.'
                )
            }
        ] + history + [{'role': 'user', 'content': user_message}]

        payload = json.dumps({
            'model': 'llama-3.1-8b-instant',
            'messages': messages,
            'max_tokens': 300,
            'temperature': 0.7,
        }).encode('utf-8')

        req = urllib.request.Request(
            'https://api.groq.com/openai/v1/chat/completions',
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {settings.GROQ_API_KEY}',
                'User-Agent': 'Django-Server',
            },
            method='POST',
        )

        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode('utf-8'))
            reply = data['choices'][0]['message']['content']
            return JsonResponse({'reply': reply})

    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print("HTTP ERROR:", e.code)
        print("BODY:", error_body)
        return JsonResponse({'error': error_body}, status=500)