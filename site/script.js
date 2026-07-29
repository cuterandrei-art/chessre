/* An curent în footer */
document.getElementById('year').textContent = new Date().getFullYear();

/* ===== Meniu mobil ===== */
const toggle = document.querySelector('.nav-toggle');
const nav = document.getElementById('primary-nav');
toggle.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Închide meniul' : 'Deschide meniul');
});
nav.querySelectorAll('a').forEach((a) =>
  a.addEventListener('click', () => {
    nav.classList.remove('open');
    toggle.setAttribute('aria-expanded', 'false');
  })
);

/* ===== Reveal la scroll ===== */
const revealEls = document.querySelectorAll(
  '.section__head, .card, .practice, .resource, .member, .mv__item, .two-col__media, .two-col__text, .cta-band__inner'
);
revealEls.forEach((el) => el.classList.add('reveal'));

const io = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        io.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.15 }
);
revealEls.forEach((el) => io.observe(el));

/* ===== Contoare animate ===== */
const counters = document.querySelectorAll('.stat__num');
const animateCount = (el) => {
  const target = +el.dataset.count;
  const duration = 1600;
  const start = performance.now();
  const step = (now) => {
    const p = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.floor(eased * target).toLocaleString('ro-RO');
    if (p < 1) requestAnimationFrame(step);
    else el.textContent = target.toLocaleString('ro-RO') + '+';
  };
  requestAnimationFrame(step);
};
const countObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        animateCount(entry.target);
        countObserver.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.5 }
);
counters.forEach((c) => countObserver.observe(c));

/* ===== Formular de contact (demo front-end) ===== */
const form = document.getElementById('contact-form');
const note = document.getElementById('form-note');
form.addEventListener('submit', (e) => {
  e.preventDefault();
  const name = form.name.value.trim();
  const email = form.email.value.trim();
  const message = form.message.value.trim();
  const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

  if (!name || !emailOk || !message) {
    note.textContent = 'Te rugăm completează numele, un email valid și mesajul.';
    note.className = 'form-note err';
    return;
  }
  note.textContent = 'Mulțumim, ' + name + '! Mesajul tău a fost înregistrat. Îți răspundem în curând.';
  note.className = 'form-note ok';
  form.reset();
});
