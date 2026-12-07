import { offCooldown, takeBudget } from './budget.js';
import { flatBurst, rnd, sphereBurst, TAU } from './emit.js';
import { fx, n } from './index.js';
import { COLORS, dust } from './presets.js';
import { kickFov } from './punch.js';
import { addShake, addShakeSmall } from './shake.js';
import { F_TWINKLE } from './sprites.js';
import { hitstop } from './time.js';

const PER_FRAME = 14;

const chips = (layer, count, x, y, z, speed, life, size, color) => {
  for (let i = 0; i < n(count); i++) layer.emit(x, y, z, rnd(speed), 4 + Math.random() * 5, rnd(speed), life, size * (0.75 + Math.random() * 0.5), color);
};

// A soul drifting up out of the body.
function soulRise(x, y, z, color, size) {
  fx.mesh.spawn('wisp', x, y + 0.3, z, color, { yaw: Math.atan2(fx.camera.position.x - x, fx.camera.position.z - z),
    s0: 0.9 * size, s1: 1.35 * size, life: 0.9, rise: 2.6, alpha: 0.9 });
}

const DEATH_STYLES = {
  jelly: (x, y, z, c, s, glow) => {
    chips(fx.debris.blob, 9, x, y, z, 5, 1.1, 0.4 * s, c);
    if (takeBudget('splat', 3)) fx.decals.add('scorch', x, fx.groundAt(x, z), z, 1.2 * s, c, 3, 0.6);
    if (takeBudget('splash', 3)) fx.mesh.spawn('crown', x, fx.groundAt(x, z), z, glow, { s0: 0.4 * s, s1: 1.7 * s, h0: 1.6 * s, h1: 0.4, life: 0.3, alpha: 0.7 });
  },
  soul: (x, y, z, c, s, glow) => {
    soulRise(x, y, z, glow, s);
    for (let i = 0; i < n(8); i++) {
      const a = i / 8 * TAU;
      fx.glow.emit(x + Math.cos(a) * 0.4, y, z + Math.sin(a) * 0.4, -Math.sin(a) * 3, 2 + Math.random() * 3, Math.cos(a) * 3, 0.8, 0.4, 0, c, { drag: 1.5 });
    }
  },
  stone: (x, y, z, c, s) => {
    chips(fx.debris.rock, 11, x, y, z, 6, 1.6, 0.34 * s, c);
    dust(x, y - 0.5, z, 6, 1.4);
  },
  smoke: (x, y, z, c, s, glow) => {
    chips(fx.debris.bone, 3, x, y, z, 4, 1, 0.3 * s, COLORS.bone);
    for (let i = 0; i < n(6); i++) fx.smoke.emit(x + rnd(0.5), y, z + rnd(0.5), rnd(1), 1.5 + Math.random(), rnd(1), 1.2, 0.8, 2, c, { alpha: 0.6, drag: 1 });
    if (takeBudget('miasma', 3)) fx.flip.play('puff', x, y + 0.4, z, glow, 1.6 * s, { life: 0.7, rise: 1.4, alpha: 0.7 });
  },
  bone: (x, y, z, c, s) => {
    chips(fx.debris.bone, 5, x, y, z, 5, 1.2, 0.32 * s, c);
    chips(fx.debris.bone, 2, x, y, z, 5, 1.2, 0.28 * s, COLORS.bone);
  },
};

// Enemy death: a Blender-rendered pop, then debris that matches what the monster was made of.
export function deathBurst(x, y, z, color, size = 1, style = 'bone', glowColor = COLORS.white) {
  const cy = y + 0.8 * size;
  if (!takeBudget('death', PER_FRAME)) { fx.glow.emit(x, cy, z, 0, 2, 0, 0.3, 0.7, 0, glowColor); return; }
  if (takeBudget('deathPop', 6)) fx.flip.play('puff', x, cy, z, glowColor, 1.6 * size, { life: 0.4, grow: 1.3, alpha: 0.9 });
  if (takeBudget('deathFlare', 3)) fx.flip.play('flare', x, cy, z, glowColor, 1.8 * size, { life: 0.3, alpha: 0.85 });
  sphereBurst(fx.glow, x, cy, z, n(5), 7, 0.32, 0.36 * size, glowColor, { drag: 4, up: 2 });
  (DEATH_STYLES[style] ?? DEATH_STYLES.bone)(x, y + 0.7 * size, z, color, size, glowColor);
  fx.glow.emit(x, cy, z, rnd(0.5), 3.5, rnd(0.5), 0.7, 0.38, 0.1, glowColor, { drag: 1.5, flags: F_TWINKLE });
  addShakeSmall(0.03 * size);
}

export function eliteDeath(x, y, z) {
  sphereBurst(fx.glow, x, y + 1, z, n(28), 12, 0.7, 0.55, COLORS.gold, { drag: 3, flags: F_TWINKLE, grav: 4 });
  flatBurst(fx.glow, x, y + 0.3, z, n(18), 14, 0.5, 0.4, COLORS.gold, { drag: 3 });
  fx.mesh.spawn('burst', x, y + 1.4, z, COLORS.gold, { s0: 0.6, s1: 3.4, life: 0.35, spin: 3 });
  fx.mesh.spawn('column', x, y, z, COLORS.gold, { s0: 1.4, s1: 2, h0: 3, h1: 8, life: 0.8, spin: 1.5, alpha: 0.75 });
  fx.mesh.spawn('rays', x, y + 0.2, z, COLORS.gold, { s0: 2, s1: 7, h0: 1, h1: 1, life: 0.6, spin: 1 });
  fx.flip.play('flare', x, y + 1.4, z, COLORS.gold, 4, { life: 0.5 });
  soulRise(x, y + 1, z, COLORS.gold, 1.8);
  for (let i = 0; i < n(14); i++) fx.debris.gem.emit(x, y + 1, z, rnd(6), 6 + Math.random() * 6, rnd(6), 1.5, 0.18, [1, 0.78, 0.22], 16);
  fx.rings.ring(x, y, z, 6, COLORS.gold, 0.55);
  fx.lights.flash(x, y + 2, z, [1, 0.8, 0.3], 40, 0.35);
  kickFov(3.5);
  fx.post?.punch(0.03);
  if (offCooldown('eliteStop', 400)) hitstop(0.07);
  addShake(0.3);
}
