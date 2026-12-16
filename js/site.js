// The menu on phones, and the cards answering the pointer.
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Menu: a modal dialog (focus kept inside, Escape closes). A link closes it, then the page scrolls to its set.
const menu = document.getElementById('menu');
document.querySelector('.menu-btn').addEventListener('click', () => menu.showModal());
menu.querySelector('.menu-close').addEventListener('click', () => menu.close());
menu.addEventListener('click', (e) => {
  const a = e.target.closest('a[href^="#"]');
  if (!a) return;
  e.preventDefault();
  menu.close();
  document.querySelector(a.getAttribute('href')).scrollIntoView({ behavior: reduced ? 'auto' : 'smooth' });
  history.replaceState(null, '', a.getAttribute('href'));
});

// Cards: held like a card under the light. It tilts toward the pointer (4 degrees at most) and a soft light follows the
// pointer across its picture; on leaving it settles back. Pointer and mouse only: on touch a card just presses in.
if (!reduced && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  const MAX = 4, K = 0.18;   // degrees; how much of the gap each frame closes (a light spring, no overshoot)
  for (const card of document.querySelectorAll('.card')) {
    let tx = 0, ty = 0, x = 0, y = 0, raf = 0;
    const step = () => {
      x += (tx - x) * K; y += (ty - y) * K;
      card.style.setProperty('--rx', `${(-y * MAX).toFixed(2)}deg`);
      card.style.setProperty('--ry', `${(x * MAX).toFixed(2)}deg`);
      raf = Math.abs(tx - x) + Math.abs(ty - y) > 0.002 ? requestAnimationFrame(step) : 0;
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(step); };
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      const u = (e.clientX - r.left) / r.width, v = (e.clientY - r.top) / r.height;
      tx = u * 2 - 1; ty = v * 2 - 1;
      card.style.setProperty('--mx', `${(u * 100).toFixed(1)}%`);
      card.style.setProperty('--my', `${(v * 100).toFixed(1)}%`);
      kick();
    });
    card.addEventListener('pointerleave', () => { tx = 0; ty = 0; kick(); });
  }
}
