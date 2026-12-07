import * as THREE from 'three';

// Floating damage numbers: a DOM pool, capped per frame by the budget except for forced ones.
const POOL = 60, LIFE = 0.75, MERGE_GAP = 0.25, MERGE_SPAN = 0.6, MERGE_R2 = 0.8;
const pool = [];
let next = 0, budget = 0;

export function initDmgNums(container) {
  for (let i = 0; i < POOL; i++) {
    const el = document.createElement('div');
    el.className = 'dmg';
    el.style.display = 'none';
    container.appendChild(el);
    pool.push({ el, t: 0, x: 0, y: 0, z: 0, vx: 0, v: 0, kind: 'n', ox: 0, oz: 0, age: 0, shownOpacity: 1, pending: null, anim: null });
  }
}

export function resetDmgBudget() { budget = 10; }

// Recent plain hits on the same spot add into one growing number instead of stacking.
function findMergeable(x, z, kind) {
  if (kind !== 'n') return null;
  for (const d of pool) {
    if (d.t > LIFE - MERGE_GAP && d.age < MERGE_SPAN && d.kind === 'n' && (d.ox - x) ** 2 + (d.oz - z) ** 2 < MERGE_R2) return d;
  }
  return null;
}

const POP = [{ scale: 1.35 }, { scale: 1 }];
const CRIT_POP = [{ scale: 1.8 }, { scale: 1 }];
const BUMP = [{ scale: 1.15 }, { scale: 1 }];
const RISE = 4.2, FADE_RATE = 4;

function sizeClass(kind, v) {
  if (kind === 'crit') return v >= 100 ? 's24' : 's16';
  return kind === 'hurt' || kind === 'boss' || v >= 60 ? 's16' : '';
}

// Runs once per frame however many hits merged into the number.
function show(d) {
  const v = Math.round(d.v), { kind } = d;
  const text = kind === 'crit' ? v + '!' : kind === 'heal' ? '+' + v : String(v);
  if (d.el.textContent !== text) d.el.textContent = text;
  d.el.className = `dmg k-${kind} ${sizeClass(kind, v)}`;
  d.el.style.display = 'block';
  d.el.style.opacity = 1;
  d.shownOpacity = 1;
  // Not getAnimations(): it forces a style recalculation on every call.
  d.anim?.cancel();
  d.anim = d.el.animate(d.pending, { duration: 200, easing: 'cubic-bezier(.2, .8, .2, 1)' });
  d.pending = null;
}

// kind: 'n' normal, 'crit', 'boss', 'heal', 'hurt'
export function dmgNum(x, y, z, value, kind = 'n', force = false) {
  if (!pool.length) return;
  const merged = findMergeable(x, z, kind);
  if (merged) { merged.v += value; merged.t = LIFE; merged.pending = BUMP; return; }
  if (!force && kind !== 'crit') { if (budget <= 0) return; budget--; }
  const d = pool[next++ % POOL];
  Object.assign(d, { t: LIFE, age: 0, x, y, z, ox: x, oz: z, vx: (Math.random() - 0.5) * (kind === 'crit' ? 3 : 1.2), v: value, kind,
    pending: kind === 'crit' ? CRIT_POP : POP });
}

const tmp = new THREE.Vector3();
export function updateDmgNums(dt, camera, w, h) {
  for (const d of pool) {
    if (d.t <= 0) continue;
    if (d.pending) show(d);
    d.t -= dt; d.age += dt; d.y += dt * RISE * Math.max(0, d.t / LIFE); d.x += d.vx * dt;
    tmp.set(d.x, d.y, d.z).project(camera);
    if (d.t <= 0 || tmp.z > 1) { d.el.style.display = 'none'; d.t = 0; continue; }
    d.el.style.translate = `${((tmp.x + 1) / 2 * w).toFixed(2)}px ${((1 - tmp.y) / 2 * h).toFixed(2)}px`;
    const opacity = Math.round(Math.min(1, d.t * FADE_RATE) * 50) / 50;
    if (opacity !== d.shownOpacity) { d.shownOpacity = opacity; d.el.style.opacity = opacity; }
  }
}

export function clearDmgNums() {
  for (const d of pool) { d.t = 0; d.el.style.display = 'none'; }
}
