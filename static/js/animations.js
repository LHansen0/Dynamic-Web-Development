import gsap from 'https://cdn.jsdelivr.net/npm/gsap@3.12.5/+esm';
import ScrollTrigger from 'https://cdn.jsdelivr.net/npm/gsap@3.12.5/ScrollTrigger/+esm';

gsap.registerPlugin(ScrollTrigger);

// Product cards stagger reveal
gsap.utils.toArray('.product-card').forEach((card, i) => {
  gsap.fromTo(card,
    { opacity: 0, y: 40 },
    {
      scrollTrigger: { trigger: card, start: 'top 92%', toggleActions: 'play none none none' },
      opacity: 1, y: 0, duration: 0.55,
      delay: (i % 4) * 0.08,
      ease: 'power2.out',
      onComplete: () => card.classList.add('revealed'),
    }
  );
});

// Section titles slide in from left
gsap.utils.toArray('.section__title').forEach(el => {
  gsap.from(el, {
    scrollTrigger: { trigger: el, start: 'top 88%' },
    x: -30, opacity: 0, duration: 0.7, ease: 'power2.out',
  });
});

// Stat counters
function animateCounter(el, target, duration = 1600) {
  let start = null;
  const step = ts => {
    if (!start) start = ts;
    const prog = Math.min((ts - start) / duration, 1);
    const ease = 1 - Math.pow(1 - prog, 3);
    el.textContent = Math.round(ease * target).toLocaleString();
    if (prog < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

const statEls = document.querySelectorAll('.stat-num[data-target]');
if (statEls.length) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        animateCounter(el, parseInt(el.dataset.target));
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.5 });
  statEls.forEach(el => observer.observe(el));
}

// About timeline items
gsap.utils.toArray('.timeline-item').forEach((item, i) => {
  gsap.from(item, {
    scrollTrigger: { trigger: item, start: 'top 88%' },
    x: -24, opacity: 0, duration: 0.6,
    delay: i * 0.1, ease: 'power2.out',
    onComplete: () => item.classList.add('revealed'),
  });
});

// FAQ accordion
document.querySelectorAll('.faq-question').forEach(btn => {
  btn.addEventListener('click', () => {
    const item = btn.parentElement;
    const isOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item.open').forEach(i => i.classList.remove('open'));
    if (!isOpen) item.classList.add('open');
  });
});

// Countdown timer (reads data-end attribute from element)
const cdEl = document.getElementById('deal-countdown');
if (cdEl) {
  const end = parseInt(cdEl.dataset.end) * 1000;
  function tick() {
    const diff = Math.max(0, end - Date.now());
    const h = String(Math.floor(diff / 3600000)).padStart(2, '0');
    const m = String(Math.floor((diff % 3600000) / 60000)).padStart(2, '0');
    const s = String(Math.floor((diff % 60000) / 1000)).padStart(2, '0');
    const hEl = document.getElementById('cd-h');
    const mEl = document.getElementById('cd-m');
    const sEl = document.getElementById('cd-s');
    if (hEl) hEl.textContent = h;
    if (mEl) mEl.textContent = m;
    if (sEl) sEl.textContent = s;
  }
  tick();
  setInterval(tick, 1000);
}

// Newsletter form AJAX
const nlForm = document.getElementById('newsletter-form');
if (nlForm) {
  nlForm.addEventListener('submit', async e => {
    e.preventDefault();
    const input = nlForm.querySelector('input[type=email]');
    const email = input.value.trim();
    const btn = nlForm.querySelector('button[type=submit]');
    const original = btn.textContent;

    if (!email) return;

    btn.textContent = 'Subscribing...';
    btn.disabled = true;

    try {
      const res = await fetch('/store/newsletter/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-CSRFToken': getCookie('csrftoken')
        },
        body: `email=${encodeURIComponent(email)}`,
      });
      const data = await res.json();

      // Clear the input field
      input.value = '';

      // Show feedback in button
      btn.textContent = data.message || 'Subscribed!';

      setTimeout(() => {
        btn.textContent = original;
        btn.disabled = false;
      }, 3000);

    } catch {
      btn.textContent = 'Error — try again';
      btn.disabled = false;
      setTimeout(() => { btn.textContent = original; }, 2500);
    }
  });
}

function getCookie(name) {
  const v = `; ${document.cookie}`.split(`; ${name}=`);
  if (v.length === 2) return v.pop().split(';').shift();
}
