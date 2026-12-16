// The hero: a blank gold-foil card on velvet, under a light that isn't on yet. It opens on that still page, then:
//   1. the velvet takes its green, spreading from where the light will come from      (1.0 s, soft)
//   2. the card comes forward off the velvet and turns with the pointer (sways on a phone)  (0.8 s, swift)
//   3. the light comes on: shafts through the haze from the top right, and the foil catches it   (1.2 s, soft)
// 0.8 s on the still page, 0.9 s between steps, then it holds the last state. With reduced motion it opens on the last
// state and nothing moves. ?state=n holds a state, keys 0-3 replay, ?paint= ?rays= ?par= take JSON overrides.
import { createHero, ready, follower, loop, lerp, part, ease, bloom, reducedMotion } from '../kit/hero.js';
import { depthLayer } from '../kit/depth.js';
import { paper } from '../kit/paper.js';
import { grain } from '../kit/grain.js';

const $ = (id) => document.getElementById(id);
const hero = $('hero');
const still = hero.querySelector('.still img');
const q = new URLSearchParams(location.search);
const over = (k, d) => ({ ...d, ...JSON.parse(q.get(k) || '{}') });

// two plates: a wide one (the card at the right, the type at the left) and a tall one (the card above the type)
const tall = matchMedia('(max-aspect-ratio: 9/10)');
const PLATES = {
  land: { pos: [0.7, 0.3], anchor: [0.8, 0.55] },
  port: { pos: [0.5, 0.3], anchor: [0.72, 0.42] },
};
const kind = () => (tall.matches ? 'port' : 'land');

// the colour the velvet takes: its hue and saturation only (mix-blend-mode: color), warm near the light, deep green away
const PAINT = over('paint', { colors: ['#6b6232', '#3f5f36', '#30543a', '#2a4a33'], colorBack: '#2a4a33', shape: 'corners',
  softness: 1, intensity: 0.2, noise: 0.3, scale: 1.3, rotation: 210, offsetX: 0.25, offsetY: -0.2 });
// the light: a low, warm spot beyond the top right corner, through haze
const RAYS = over('rays', { fit: 'cover', scale: 1.2, offsetX: 0.9, offsetY: -0.95, colorBack: '#00000000', colorBloom: '#ffcf7a',
  colors: ['#ffe2a6c0', '#ffc96f8c', '#fff0cf70'], density: 0.32, spotty: 0.3, midSize: 0.15, midIntensity: 0.55, intensity: 0.85,
  bloom: 0.45, speed: 0.35 });
// the parallax: a point at depth 1 moves `shift` of the hero's width; the card grows about its own middle
const PAR = over('par', { shift: 0.06, zoom: 0.18, drift: 0.03 });

let layers = { photo: null, card: null }, plate = null, lit = 0, amount = 0, visible = true;

async function mount(k) {
  const dir = `img/hero/${k}`, { pos } = PLATES[k];
  const holders = ['photo', 'card'].map((id) => { const d = document.createElement('div'); $(id).append(d); return d; });
  const [photo, card] = await Promise.all([
    depthLayer(holders[0], { src: `${dir}-photo-dark.webp`, lit: `${dir}-photo-lit.webp`, depth: `${dir}-depth.png`, position: pos }),
    depthLayer(holders[1], { src: `${dir}-card-dark.webp`, lit: `${dir}-card-lit.webp`, depth: `${dir}-depth.png`, position: pos, edge: 'clear' }),
  ]);
  for (const id of ['photo', 'card']) while ($(id).children.length > 1) $(id).firstElementChild.remove();
  layers = { photo, card };
  plate = k;
  photo.set({ lit }); card.set({ lit });
}

try {
  await mount(kind());
} catch (e) {
  // no WebGL2: the page keeps its still, shown as the final state
  console.warn('hero effects off:', e.message);
  still.src = `img/hero/${kind()}-still-final.webp`;
  throw e;
}

grain($('grain'), { amount: 1, size: 320, scale: 1.5 });
const paint = await paper($('paint'), 'grain-gradient', { fit: 'cover', speed: 0, ...PAINT });
const rays = await paper($('rays'), 'god-rays', { ...RAYS, intensity: 0 }, { preset: 'Linear' });

const ptr = follower(hero, { pose: [0.5, -0.3] });
loop((now) => {
  ptr.tick(now);
  if (!visible || !layers.photo) return;
  const w = hero.clientWidth, ax = -ptr.x * amount, ay = -ptr.y * amount;
  const shift = [ax * PAR.shift * w, ay * PAR.shift * w * 0.4], anchor = PLATES[plate].anchor;
  layers.photo.set({ shift, zoom: PAR.zoom * amount, anchor });
  layers.card.set({ shift, zoom: PAR.zoom * amount, anchor });
  const drift = `translate(${-ax * PAR.drift * w}px, ${-ay * PAR.drift * w * 0.3}px)`;
  $('paint').style.transform = drift;
  $('rays').style.transform = drift;
});

// off screen, nothing draws: the parallax skips its frames and the shafts stop moving
new IntersectionObserver(([e]) => {
  visible = e.isIntersecting;
  if (!reducedMotion) rays.mount.setSpeed(visible ? RAYS.speed : 0);
}).observe(hero);

// crossing between wide and tall swaps the plate, in place, on whatever state the hero is in
tall.addEventListener('change', () => mount(kind()).catch(() => {}));

const effects = [
  { name: 'The velvet takes its green', dur: 1.0, ease: ease.soft, apply(p) {
    bloom($('paint'), 0.96, 0.04, p, 640);
  } },
  { name: 'The card comes forward', dur: 0.8, ease: ease.swift, apply(p) { amount = p; } },
  { name: 'The light comes on', dur: 1.2, ease: ease.soft, apply(p) {
    lit = p;
    layers.photo.set({ lit: p });
    layers.card.set({ lit: p });
    $('rays').style.opacity = part(p, 0, 0.3);
    rays.set({ intensity: lerp(0, RAYS.intensity, p) });
  } },
];
const ladder = createHero(effects);
await ready();
still.parentElement.hidden = true;   // the canvases now draw the same picture
ladder.play();
