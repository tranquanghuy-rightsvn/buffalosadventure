// Shared behaviours for every page. Each block runs only if its elements exist.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const params = new URLSearchParams(location.search);

// Tour length filters (home)
const grid = $('#tourGrid');
if (grid) $$('.filter').forEach(b => b.addEventListener('click', () => {
  $$('.filter').forEach(x => x.classList.toggle('is-active', x === b));
  $$('.tour', grid).forEach(el => { el.hidden = b.dataset.filter !== 'all' && el.dataset.len !== b.dataset.filter; });
}));

// Header shadow + mobile menu
const header = $('#header');
addEventListener('scroll', () => header.classList.toggle('is-scrolled', scrollY > 10), {passive: true});
const burger = $('#burger');
const nav = $('#mainNav');
const setMenu = open => {
  nav.classList.toggle('is-open', open);
  burger.setAttribute('aria-expanded', open);
  burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  if (open) nav.style.maxHeight = (innerHeight - header.getBoundingClientRect().bottom) + 'px';
};
burger.addEventListener('click', () => setMenu(!nav.classList.contains('is-open')));
nav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('is-open')) { setMenu(false); burger.focus(); } });
matchMedia('(min-width:901px)').addEventListener('change', e => { if (e.matches) setMenu(false); });

// Photo lightbox
const lb = $('#lightbox');
if (lb) {
  const items = $$('.album__item');
  const img = lb.appendChild(document.createElement('img'));
  img.alt = '';
  let i = 0;
  const show = n => { i = (n + items.length) % items.length; img.src = items[i].dataset.full; lb.hidden = false; document.body.style.overflow = 'hidden'; };
  const close = () => { lb.hidden = true; document.body.style.overflow = ''; };
  items.forEach((b, n) => b.addEventListener('click', () => show(n)));
  $('.lightbox__close', lb).addEventListener('click', close);
  $('.lightbox__nav--prev', lb).addEventListener('click', () => show(i - 1));
  $('.lightbox__nav--next', lb).addEventListener('click', () => show(i + 1));
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  addEventListener('keydown', e => {
    if (lb.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
}

// Contact form -> Google Apps Script (saves to the CMS sheet "Leads" + emails EMAIL_NOTIFY).
// ?tour=ID and ?type=style preselect. text/plain body = no CORS preflight (Apps Script can't answer one).
const CMS_URL = 'https://script.google.com/macros/s/AKfycbyjkfSDF1VQ8rk2_synO0laQpGM7hGcyMr7555AwQozAFTLrUTD49VvG1RdkI6PsdQ5/exec';
const form = $('#contactForm');
if (form) {
  if (params.get('tour')) $('#tourSelect').value = params.get('tour');
  if (params.get('type')) $('#typeSelect').value = params.get('type');
  const btn = $('button[type="submit"]', form);
  const label = sel => (sel.value ? sel.options[sel.selectedIndex].text : '');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    $('#formOk').hidden = true;
    $('#formErr').hidden = true;
    const f = form.elements;
    const data = {
      name: f.name.value, email: f.email.value, type: label(f.type), tour: label(f.tour),
      date: f.date.value, people: f.people.value, message: f.message.value, page: location.pathname + location.search,
    };
    btn.disabled = true;
    const text = btn.textContent;
    btn.textContent = 'Sending…';
    try {
      const res = await fetch(CMS_URL, { method: 'POST', body: JSON.stringify(data) });
      const out = await res.json();
      if (!out.ok) throw new Error(out.error || 'failed');
      form.reset();
      $('#formOk').hidden = false;
    } catch (err) {
      $('#formErr').hidden = false;
    } finally {
      btn.disabled = false;
      btn.textContent = text;
    }
  });
}

// Reveal on scroll
const io = new IntersectionObserver(entries => entries.forEach(en => {
  if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
}), {rootMargin: '0px 0px -10% 0px'});
$$('.section .h2, .why__card, .split, .banner__inner, .feature, .bike, .member, .album, .card, .point, .style').forEach(el => { el.classList.add('reveal'); io.observe(el); });
