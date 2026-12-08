import { fx } from '../fx/index.js';
import { COLORS, dustColumn } from '../fx/presets.js';
import { addShake } from '../fx/shake.js';
import { sfx } from '../audio/sfx.js';

// Each behavior sets the desired velocity in `m` (m.x, m.z) and may set E.yoff[k].
// c = { dt, S, d, dx, dz, speed, hurtPlayer, shots }.

const toward = (m, c, mul = 1) => { m.x = c.dx / c.d * c.speed * mul; m.z = c.dz / c.d * c.speed * mul; };

function chase(E, k, T, c, m) { toward(m, c); }

function hop(E, k, T, c, m) {
  const cycle = (E.st[k] += c.dt * 1.5) % 1;
  const air = cycle < 0.55;
  E.yoff[k] = air ? Math.sin(cycle / 0.55 * Math.PI) * 0.9 * E.scale[k] : 0;
  if (air) toward(m, c, 1.8); else { m.x = 0; m.z = 0; }
}

function fly(E, k, T, c, m) {
  const t = c.S.t * 4 + E.phase[k] * 3;
  toward(m, c);
  const side = Math.sin(t) * c.speed * 0.7;
  m.x += -c.dz / c.d * side; m.z += c.dx / c.d * side;
  E.yoff[k] = 1.4 + Math.sin(t * 0.7) * 0.4;
}

function phase(E, k, T, c, m) {
  toward(m, c);
  E.yoff[k] = 0.35 + Math.sin(c.S.t * 2 + E.phase[k] * 3) * 0.25;
}

// Golem: stops near the player, shows a ground ring, then slams the area.
function slam(E, k, T, c, m) {
  const R = 3.2 * E.scale[k] / 1.8;
  if (E.mode[k] === 0) {
    toward(m, c);
    E.st[k] -= c.dt;
    if (c.d < R && E.st[k] <= 0) {
      E.mode[k] = 1; E.st[k] = 0.9; E.atk[k] = c.S.t;
      fx.rings.telegraph(E.x[k], E.y[k], E.z[k], R, [1, 0.25, 0.2], 0.9);
      sfx('warn', { x: E.x[k], z: E.z[k] });
    }
    return;
  }
  m.x = 0; m.z = 0;
  if ((E.st[k] -= c.dt) <= 0) {
    E.mode[k] = 0; E.st[k] = 2.5;
    dustColumn(E.x[k], E.y[k], E.z[k], R * 0.8);
    fx.rings.ring(E.x[k], E.y[k], E.z[k], R * 1.2, COLORS.orange, 0.4);
    fx.decals.add('crack', E.x[k], E.y[k], E.z[k], R * 0.7, [0.1, 0.08, 0.06], 5, 0.7);
    addShake(0.25);
    sfx('golem_slam', { x: E.x[k], z: E.z[k] });
    if (c.d < R && Math.abs(E.y[k] - c.S.y) < 2) c.hurtPlayer(T.dmg * 1.5, k);
  }
}

// Dullahan: throws its head from range, charges in a straight line at mid range.
function knight(E, k, T, c, m) {
  if (E.mode[k] === 0) {
    toward(m, c);
    E.st[k] -= c.dt;
    if (E.st[k] > 0) return;
    if (c.d > 7 && c.d < 22) {
      if (!c.shots.fire(E.x[k], E.y[k] + 1.8 * E.scale[k], E.z[k], c.S, T.dmg * 0.8, { src: T.id })) { E.st[k] = 0.3 + Math.random() * 0.6; return; }
      E.atk[k] = c.S.t;
      E.st[k] = 2.6 + Math.random();
    } else if (c.d <= 7 && c.d > 2.5) {
      E.mode[k] = 1; E.st[k] = 0.5;
      E.sv[k] = Math.atan2(c.dx, c.dz);
      fx.rings.ring(E.x[k], E.y[k], E.z[k], 2.2, COLORS.purple, 0.5);
      sfx('warn', { x: E.x[k], z: E.z[k] });
    }
    return;
  }
  if (E.mode[k] === 1) {
    m.x = 0; m.z = 0;
    if ((E.st[k] -= c.dt) <= 0) { E.mode[k] = 2; E.st[k] = 0.6; E.atk[k] = c.S.t; sfx('dash', { x: E.x[k], z: E.z[k] }); }
    return;
  }
  m.x = Math.sin(E.sv[k]) * 14; m.z = Math.cos(E.sv[k]) * 14;
  fx.glow.emit(E.x[k], E.y[k] + 1, E.z[k], 0, 0.5, 0, 0.35, 0.9, 0, COLORS.purple);
  if ((E.st[k] -= c.dt) <= 0) { E.mode[k] = 0; E.st[k] = 1.5; }
}

const WINDUP = 0.6, RUSH_TIME = 0.55, RUSH_SPEED = 14;

// Orc and elite trolls: stop, flash a warning ring, then dash in a straight line.
function charge(E, k, T, c, m) {
  if (E.mode[k] === 0) {
    toward(m, c);
    E.st[k] -= c.dt;
    if (E.st[k] <= 0 && c.d < 12 && c.d > 3) {
      E.mode[k] = 1; E.st[k] = WINDUP;
      E.sv[k] = Math.atan2(c.dx, c.dz);
      fx.rings.telegraph(E.x[k], E.y[k], E.z[k], 2.4 * E.scale[k], [1, 0.35, 0.15], WINDUP);
      sfx('warn', { x: E.x[k], z: E.z[k] });
    }
    return;
  }
  if (E.mode[k] === 1) {
    m.x = 0; m.z = 0;
    if ((E.st[k] -= c.dt) <= 0) { E.mode[k] = 2; E.st[k] = RUSH_TIME; E.atk[k] = c.S.t; sfx('dash', { x: E.x[k], z: E.z[k] }); }
    return;
  }
  m.x = Math.sin(E.sv[k]) * RUSH_SPEED; m.z = Math.cos(E.sv[k]) * RUSH_SPEED;
  fx.glow.emit(E.x[k], E.y[k] + 1, E.z[k], 0, 0.5, 0, 0.35, 0.9, 0, COLORS.orange);
  if ((E.st[k] -= c.dt) <= 0) { E.mode[k] = 0; E.st[k] = 2.5 + Math.random() * 2; }
}

const HAUNT_NEAR = 8, HAUNT_FAR = 14, WISP = { speed: 7, scale: 0.55 };

// Ghost: floats at mid range and spits slow wisps instead of closing in.
function haunt(E, k, T, c, m) {
  phase(E, k, T, c, m);
  const pull = c.d > HAUNT_FAR ? 1 : c.d < HAUNT_NEAR ? -0.8 : 0.1;
  m.x *= pull; m.z *= pull;
  if ((E.st[k] -= c.dt) > 0 || c.d < HAUNT_NEAR || c.d > 20) return;
  if (!c.shots.fire(E.x[k], E.y[k] + 1.2 * E.scale[k], E.z[k], c.S, T.dmg * 0.7, { ...WISP, color: COLORS.cyan, src: T.id })) { E.st[k] = 0.3 + Math.random() * 0.5; return; }
  E.atk[k] = c.S.t;
  E.st[k] = 3.2 + Math.random() * 1.5;
}

export const BEHAVIORS = { chase, hop, fly, slam, knight, charge, haunt };
