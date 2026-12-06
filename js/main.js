// chris.crossett.net — site behaviour (no dependencies).
// Theme: the <head> script applies the saved choice (else dark) before paint;
// the toggle switches and remembers it as localStorage 'crossett-theme', and
// announces the change with a 'themechange' event so charts can re-render.
(function () {
  const root = document.documentElement;
  const KEY = 'crossett-theme';

  // ----- theme toggle -----
  const btn = document.querySelector('.theme-toggle');
  const isDark = () => root.getAttribute('data-theme') === 'dark';
  const label = () => {
    if (!btn) return;
    const text = isDark() ? 'Switch to light mode' : 'Switch to dark mode';
    btn.setAttribute('aria-label', text); btn.setAttribute('title', text);
  };
  label();
  btn?.addEventListener('click', () => {
    const dark = !isDark();
    if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    try { localStorage.setItem(KEY, dark ? 'dark' : 'light'); } catch (e) { /* storage blocked: still switches */ }
    label();
    window.dispatchEvent(new CustomEvent('themechange'));
  });

  // ----- mobile nav -----
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('site-nav');
  toggle?.addEventListener('click', () => {
    const open = !nav.classList.contains('open');
    nav.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Close' : 'Menu';
  });

  // ----- "The Plan" menu (click / keyboard; hover handled in CSS) -----
  document.querySelectorAll('.has-menu > button').forEach((b) => {
    b.addEventListener('click', (e) => {
      e.stopPropagation();
      const li = b.parentElement;
      const open = !li.classList.contains('open');
      document.querySelectorAll('.has-menu.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false'); });
      li.classList.toggle('open', open);
      b.setAttribute('aria-expanded', String(open));
    });
  });
  document.addEventListener('click', () => document.querySelectorAll('.has-menu.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false'); }));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') document.querySelectorAll('.has-menu.open').forEach((x) => { x.classList.remove('open'); x.firstElementChild.setAttribute('aria-expanded', 'false'); x.firstElementChild.focus(); }); });

  // ----- current page -----
  const here = (location.pathname.split('/').pop() || 'index.html').replace(/^$/, 'index.html');
  document.querySelectorAll('.site-nav a').forEach((a) => {
    if (a.getAttribute('href') === here) a.setAttribute('aria-current', 'page');
  });
})();
