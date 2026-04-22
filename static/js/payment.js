// Stripe payment form handler
// Stripe.js is loaded via script tag in payment.html

document.addEventListener('DOMContentLoaded', () => {
  const publishableKey = document.getElementById('stripe-pk')?.dataset.key;
  const clientSecret  = document.getElementById('stripe-cs')?.dataset.secret;
  const form          = document.getElementById('payment-form');
  const submitBtn     = document.getElementById('submit-btn');
  const errorEl       = document.getElementById('card-errors');
  const piInput       = document.getElementById('payment-intent-id');

  if (!publishableKey || !clientSecret || !form) return;

  const stripe  = Stripe(publishableKey);
  const elements = stripe.elements();

  const cardElement = elements.create('card', {
    style: {
      base: {
        color: '#ffffff',
        fontFamily: '"Inter", sans-serif',
        fontSize: '15px',
        '::placeholder': { color: '#B0B0BA' },
        iconColor: '#00FFC2',
      },
      invalid: { color: '#F7C1C1', iconColor: '#F7C1C1' },
    },
  });
  cardElement.mount('#card-element');

  cardElement.addEventListener('change', event => {
    errorEl.textContent = event.error ? event.error.message : '';
  });

  form.addEventListener('submit', async e => {
    e.preventDefault();
    submitBtn.disabled = true;
    submitBtn.textContent = 'Processing...';

    const { error, paymentIntent } = await stripe.confirmCardPayment(clientSecret, {
      payment_method: { card: cardElement },
    });

    if (error) {
      errorEl.textContent = error.message;
      submitBtn.disabled = false;
      submitBtn.textContent = 'Pay now';
    } else if (paymentIntent.status === 'succeeded') {
      piInput.value = paymentIntent.id;
      submitBtn.textContent = 'Payment confirmed!';
      form.submit();
    }
  });
});
