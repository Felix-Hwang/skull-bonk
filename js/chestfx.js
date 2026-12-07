import { chestRevealBurst } from './chests.js';
import { createConfetti } from './confetti.js';
import { fx } from './fx/index.js';
import { RARITY } from './items.js';
import { settings } from './settings.js';

const PIXEL = 3, MIN_QUALITY = 0.5, SPIN_MS = 14000;
const BURST = [30, 50, 80, 120], RAIN_SECONDS = [0, 0.6, 1.2, 2], RAIN_RATE = 40, SPARKLE_RATE = [4, 7, 11, 16];
const RAY_ALPHA = [0.18, 0.26, 0.36, 0.48], RAY_PERIOD = [30, 24, 18, 14];
const LAYER_STYLE = 'position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden';
const CANVAS_STYLE = 'position:absolute;inset:0;width:100%;height:100%';

let layer = null, rays = null, confetti = null, run = null;

function hexToRgb(hex) {
  const v = parseInt(hex.slice(1), 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}

function ensureLayer() {
  if (layer) return;
  layer = document.createElement('div');
  layer.style.cssText = LAYER_STYLE;
  rays = document.createElement('div');
  rays.style.cssText = 'position:absolute;border-radius:50%;will-change:transform';
  const canvas = document.createElement('canvas');
  canvas.style.cssText = CANVAS_STYLE;
  layer.append(rays, canvas);
  confetti = createConfetti(canvas);
}

function showRays(cx, cy, rarity, rgb) {
  const size = Math.round(Math.hypot(innerWidth, innerHeight) * 1.1), period = RAY_PERIOD[rarity];
  const tint = `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${RAY_ALPHA[rarity]})`;
  Object.assign(rays.style, {
    width: size + 'px', height: size + 'px', left: cx + 'px', top: cy + 'px',
    background: `repeating-conic-gradient(${tint} 0deg ${period * 0.35}deg, transparent ${period * 0.35}deg ${period}deg)`,
    maskImage: 'radial-gradient(circle, #000 4%, transparent 68%)', webkitMaskImage: 'radial-gradient(circle, #000 4%, transparent 68%)',
  });
  rays.getAnimations().forEach(a => a.cancel());
  rays.style.transform = 'translate(-50%,-50%)';
  if (!settings.calm) rays.animate([{ transform: 'translate(-50%,-50%) rotate(0deg)' }, { transform: 'translate(-50%,-50%) rotate(360deg)' }], { duration: SPIN_MS, iterations: Infinity });
  rays.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 400, fill: 'both' });
}

function tick(now) {
  if (!run) return;
  if (run.modal.classList.contains('hidden')) { stopChestCelebration(); return; }
  const dt = Math.min(0.05, (now - run.last) / 1000);
  run.last = now;
  run.age += dt;
  emit(dt);
  confetti.step(dt);
  run.raf = requestAnimationFrame(tick);
}

function emit(dt) {
  const { rarity, colors } = run;
  run.rainDebt += RAIN_RATE * dt;
  if (run.age < RAIN_SECONDS[rarity] && run.rainDebt >= 1) { confetti.rain(Math.floor(run.rainDebt), colors); run.rainDebt %= 1; }
  run.sparkleDebt += SPARKLE_RATE[rarity] * fx.q * dt;
  for (; run.sparkleDebt >= 1; run.sparkleDebt--) confetti.sparkle(run.cx, run.cy, run.radius, colors);
}

export function startChestCelebration(rarity, slotEl) {
  stopChestCelebration();
  const modal = slotEl.closest('.modal') ?? slotEl.parentElement;
  if (modal.classList.contains('hidden')) return;
  chestRevealBurst(rarity);
  if (fx.q < MIN_QUALITY) return;
  ensureLayer();
  modal.prepend(layer);
  const box = slotEl.getBoundingClientRect(), cx = box.left + box.width / 2, cy = box.top + box.height / 2;
  const rgb = hexToRgb(RARITY[rarity].color);
  confetti.resize(Math.ceil(innerWidth / PIXEL), Math.ceil(innerHeight / PIXEL));
  const colors = [RARITY[rarity].color, '#ffffff', '#FFC85C', '#' + rgb.map(v => Math.min(255, v + 90).toString(16).padStart(2, '0')).join('')];
  run = { rarity, modal, colors, cx: cx / PIXEL, cy: cy / PIXEL, radius: box.width / 2 / PIXEL + 6, age: 0, rainDebt: 0, sparkleDebt: 0, last: performance.now(), raf: 0 };
  layer.style.display = 'block';
  showRays(cx, cy, rarity, rgb);
  confetti.burst(run.cx, run.cy, Math.round(BURST[rarity] * fx.q), colors);
  run.raf = requestAnimationFrame(tick);
}

export function stopChestCelebration() {
  if (run) cancelAnimationFrame(run.raf);
  run = null;
  if (!layer) return;
  rays.getAnimations().forEach(a => a.cancel());
  confetti.clear();
  layer.style.display = 'none';
}
