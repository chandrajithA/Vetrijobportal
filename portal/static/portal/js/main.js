// portal/static/portal/js/main.js

// Prevent double-submit on any form with class 'inline' or standard forms
document.addEventListener('submit', (e) => {
  const btn = e.target.querySelector('button[type="submit"], .btn');
  if (btn) { btn.disabled = true; setTimeout(() => btn.disabled = false, 3000); }
});

// Improve keyboard focus styles for accessibility (optional)
document.addEventListener('keydown', (e) => {
  if (e.key === 'Tab') document.body.classList.add('show-focus');
});
