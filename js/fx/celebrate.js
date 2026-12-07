import { rnd, sphereBurst, TAU } from './emit.js';
import { after, fx, n } from './index.js';
import { COLORS, explosion, FIREWORK_COLORS } from './presets.js';
import { kickFov } from './punch.js';
import { addShake } from './shake.js';
import { settings } from '../settings.js';
import { F_BURST, F_TRAIL, F_TWINKLE } from './sprites.js';

const BEAM_LIFT = 1;

export function rarityBeam(x, y, z, color, life = 1.6, size = 1) {
  const mouth = y + BEAM_LIFT;
  fx.mesh.spawn('column', x, mouth, z, color, { s0: 0.7 * size, s1: 1.4 * size, h0: 4, h1: 15 * size, life, spin: 1.4, alpha: 0.45, hold: true });
  fx.mesh.spawn('swirl', x, mouth, z, color, { s0: 1.6 * size, s1: 0.9 * size, h0: 2, h1: 6 * size, life: life * 0.8, spin: 6, alpha: 0.7 });
  fx.rings.pillar(x, mouth, z, 0.55 * size, 18, color, life);
  fx.rings.ring(x, y, z, 5 * size, color, 0.6);
  fx.lights.flash(x, y + 2, z, color.map(c => Math.min(1, c / 2)), 50, 0.8, 16);
}

// Fireworks: rockets streak upward with spark trails and burst into colored spheres at the apex.
export function fireworks(x, y, z, rockets = 6, volleys = 1, palette = FIREWORK_COLORS, gap = 0.7) {
  const count = settings.calm ? Math.ceil(rockets / 3) : rockets;
  for (let v = 0; v < volleys; v++) {
    for (let i = 0; i < count; i++) {
      after(v * gap + i * 0.08, () => {
        const vy = 9.5 + Math.random() * 2.5, g = 9;
        const color = palette[Math.floor(Math.random() * palette.length)];
        fx.glow.emit(x + rnd(0.3), y + 0.6, z + rnd(0.3), rnd(4), vy, rnd(4), vy / g, 0.55, 0.45, color,
          { grav: g, flags: F_TRAIL | F_BURST });
      });
    }
  }
}

export function initFireworkBurst() {
  fx.glow.onBurst = (layer, k) => {
    const c = [layer.r[k], layer.g[k], layer.b[k]], x = layer.px[k], y = layer.py[k], z = layer.pz[k];
    sphereBurst(layer, x, y, z, n(44), 8, 1.5, 0.45, c, { drag: 1.6, grav: 3, flags: F_TWINKLE });
    fx.flip.play('flare', x, y, z, c, 2.6, { life: 0.55 });
    fx.lights.flash(x, y, z, c.map(v => Math.min(1, v / 2)), 30, 0.4, 24);
  };
}

export function bossDeath(x, y, z) {
  fx.mesh.spawn('column', x, y, z, COLORS.gold, { s0: 2.2, s1: 3.6, h0: 6, h1: 18, life: 2.2, spin: 1, alpha: 0.45, hold: true, delay: 0.5 });
  fx.mesh.spawn('rays', x, y + 0.3, z, COLORS.gold, { s0: 3, s1: 12, h0: 1, h1: 1, life: 1.4, spin: 0.8 });
  for (let i = 0; i < 3; i++) fx.mesh.spawn('crown', x, y, z, COLORS.orange, { yaw: i, s0: 1.5, s1: 8 + i * 2, h0: 3, h1: 4, life: 0.7, delay: i * 0.3 });
  for (let i = 0; i < 5; i++) after(i * 0.18, () => explosion(x + rnd(2.5), y + Math.random() * 2, z + rnd(2.5), 2.5, i % 2 ? COLORS.orange : COLORS.gold));
  after(1, () => fireworks(x, y, z, 8, 2));
  fx.post?.flash([1, 1, 1], 0.6);
  fx.post?.punch(0.06);
  kickFov(9);
}

const CHEST_FX = [
  { rockets: 5, volleys: 2, beams: 1, shower: 30 },
  { rockets: 7, volleys: 2, beams: 2, shower: 48 },
  { rockets: 8, volleys: 3, beams: 2, shower: 70 },
  { rockets: 10, volleys: 4, beams: 3, shower: 96 },
];
const WAVE_GAP = 0.8;
const GEM_COLORS = [[1, 0.8, 0.2], [1, 0.3, 0.4], [0.3, 0.8, 1], [0.5, 1, 0.4]];
const LID_DELAY = 0.2;
const lighten = color => color.map(v => Math.min(1, 0.5 + v * 0.25));
const chestPalette = color => [color, color, ...FIREWORK_COLORS];

function gemShower(x, y, z, count) {
  for (let i = 0; i < n(count); i++) {
    const a = Math.random() * TAU, v = 3 + Math.random() * 5;
    fx.debris.gem.emit(x, y + 0.9, z, Math.cos(a) * v, 7 + Math.random() * 7, Math.sin(a) * v, 2.2, 0.17 + Math.random() * 0.1, GEM_COLORS[i % 4], 14);
  }
}

function gemRain(x, y, z, count) {
  for (let i = 0; i < n(count); i++) {
    fx.debris.gem.emit(x + rnd(5), y + 9 + Math.random() * 3, z + rnd(5), rnd(1.5), -2, rnd(1.5), 1.8, 0.14 + Math.random() * 0.1, GEM_COLORS[i % 4], 14);
  }
}

// The moment the lid flies up: light pours out of the box and a rune circle brands the ground.
function lidBurst(x, y, z, rarity, color) {
  fx.mesh.spawn('sigil', x, y + 0.14, z, color, { s0: 2, s1: 3.4 + rarity * 0.5, h0: 1, h1: 1, life: 2.4, spin: 1.5, hold: true });
  fx.mesh.spawn('rays', x, y + 1.1, z, color, { s0: 1, s1: 4.5 + rarity, h0: 1, h1: 1, life: 0.9, spin: 2 });
  fx.mesh.spawn('burst', x, y + 1.1, z, color, { s0: 0.4, s1: 2.2 + rarity * 0.4, life: 0.3, spin: 3 });
  fx.flip.play('flare', x, y + 1.3, z, color, 3 + rarity * 0.5, { life: 0.55, rot: 0 });
  fx.flip.play('puff', x, y + 1, z, color, 2, { life: 0.8, rise: 2 });
}

function chestWave(x, y, z, wave, color, shower) {
  fx.mesh.spawn('crown', x, y, z, color, { yaw: wave * 0.4, s0: 1, s1: 5 + wave * 2, h0: 1.8, h1: 2.4, life: 0.6 });
  fx.rings.ring(x, y, z, 6 + wave * 2.5, color, 0.6);
  fx.lights.flash(x, y + 2.5, z, lighten(color), 60, 0.45, 30);
  gemShower(x, y, z, shower);
  gemRain(x, y, z, shower * 0.5);
}

// The big burst when a chest opens: more rockets and waves per rarity, shockwaves, beams, a gem shower and screen flash.
export function chestFireworks(x, y, z, rarity, color) {
  const c = CHEST_FX[rarity];
  fireworks(x, y, z, c.rockets, c.volleys, chestPalette(color), WAVE_GAP);
  after(LID_DELAY, () => lidBurst(x, y, z, rarity, color));
  for (let w = 0; w < c.volleys; w++) after(LID_DELAY + w * WAVE_GAP, () => chestWave(x, y, z, w, color, c.shower / c.volleys));
  for (let b = 0; b < c.beams; b++) {
    after(LID_DELAY + b * 0.25, () => rarityBeam(x + (b ? rnd(2) : 0), y, z + (b ? rnd(2) : 0), color, 1.6 + b * 0.3, b ? 0.7 : 1));
  }
  after(LID_DELAY, () => fx.post?.flash(lighten(color), 0.3 + rarity * 0.1));
  if (rarity >= 1) fx.post?.chroma(0.01 + rarity * 0.005);
  addShake(0.25 + rarity * 0.05);
}

// The second burst when the reward is revealed in the overlay.
export function chestReveal(x, y, z, rarity, color) {
  const c = CHEST_FX[rarity];
  fireworks(x, y, z, Math.round(c.rockets * 0.6), rarity >= 2 ? 2 : 1, chestPalette(color), WAVE_GAP);
  rarityBeam(x, y, z, color, 1.2, 1.2);
  fx.rings.ring(x, y, z, 9, color, 0.7);
  gemShower(x, y, z, c.shower * 0.5);
  fx.post?.flash(lighten(color), 0.2 + rarity * 0.05);
  addShake(0.15);
}
