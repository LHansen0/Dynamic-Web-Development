function getCookie(name) {
  const v = `; ${document.cookie}`.split(`; ${name}=`);
  if (v.length === 2) return v.pop().split(';').shift();
}

function showToast(msg, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = 'toast';
  if (type === 'error') {
    toast.style.background = 'var(--danger-bg)';
    toast.style.borderColor = 'var(--danger-text)';
    toast.style.color = 'var(--danger-text)';
  }
  toast.innerHTML = `<div class="toast__dot" style="${type === 'error' ? 'background:var(--danger-text)' : ''}"></div><span>${msg}</span>`;
  container.appendChild(toast);
  requestAnimationFrame(() => requestAnimationFrame(() => toast.classList.add('show')));
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 500);
  }, 3000);
}

function updateBadge(count) {
  const badge = document.getElementById('cart-badge');
  if (!badge) return;
  badge.textContent = count;
  badge.style.display = count > 0 ? 'flex' : 'none';
  badge.animate([{ transform: 'scale(1.6)' }, { transform: 'scale(1)' }], { duration: 300, easing: 'cubic-bezier(.34,1.56,.64,1)' });
}

async function addToCart(productId, btn) {
  const original = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'Adding...';
  try {
    const res = await fetch(`/cart/add/${productId}/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
      body: JSON.stringify({ quantity: 1 }),
    });
    const data = await res.json();

    if (!res.ok) {
      // Show stock error
      showToast(data.error || 'Could not add to cart.', 'error');
      btn.textContent = original;
      btn.disabled = false;
      return;
    }

    updateBadge(data.cart_count);
    showToast(data.message || 'Added to cart!');
    btn.textContent = 'Added!';
    btn.style.background = 'var(--success-bg)';
    btn.style.color = 'var(--success-text)';
    setTimeout(() => {
      btn.textContent = original;
      btn.style.background = '';
      btn.style.color = '';
      btn.disabled = false;
    }, 1800);
  } catch {
    btn.textContent = original;
    btn.disabled = false;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.js-add-to-cart').forEach(btn => {
    btn.addEventListener('click', () => addToCart(btn.dataset.productId, btn));
  });
});

