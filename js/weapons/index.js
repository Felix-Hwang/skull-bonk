import { localize, t } from '../i18n/index.js';
import { aura } from './aura.js';
import { bomb } from './bomb.js';
import { bone } from './bone.js';
import { boomerang } from './boomerang.js';
import { lance } from './lance.js';
import { lightning } from './lightning.js';
import { orbs } from './orbs.js';
import { shockwave } from './shockwave.js';
import { spikes } from './spikes.js';

export const WEAPONS = [bone, shockwave, orbs, boomerang, lightning, bomb, aura, spikes, lance];
const fmt = n => String(+n.toFixed(1));

// Level 1 shows the weapon's description; later levels list every stat that changes.
function levelDesc(w, l) {
  if (l === 1) return t(`weapon.${w.id}.desc`);
  return Object.entries(w.levels)
    .filter(([, values]) => values[l - 1] !== values[l - 2])
    .map(([stat, values]) => `${t(`weaponStat.${stat}`)} ${fmt(values[l - 2])} → ${fmt(values[l - 1])}`)
    .join(' · ');
}

for (const w of WEAPONS) {
  localize(w, 'weapon', ['name']);
  w.desc = l => levelDesc(w, l);
  if (w.evo) Object.defineProperties(w.evo, {
    name: { get: () => t(`weapon.${w.id}.evo.name`) },
    desc: { get: () => t(`weapon.${w.id}.evo.desc`) },
  });
}
export const WEAPON_BY_ID = Object.fromEntries(WEAPONS.map(w => [w.id, w]));
export const MAX_SLOTS = 6, MAX_LEVEL = 5;

// Instantiates every weapon once; only the ones in S.weapons run.
export function createArsenal(ctx) {
  const inst = Object.fromEntries(WEAPONS.map(w => [w.id, w.create(ctx)]));
  const { S } = ctx;
  return {
    clear() { for (const w of Object.values(inst)) w.clear(); },
    // Returns the angle of an aimed throw that went out this frame (bone before boomerang), else null.
    update(dt, groundAt) {
      const thrown = {};
      for (const w of S.weapons) thrown[w.id] = inst[w.id].update(dt, w, groundAt);
      return thrown.bone ?? thrown.boomerang ?? null;
    },
    sync(dt, time) {
      for (const w of S.weapons) inst[w.id].sync(dt, time, w);
    },
  };
}

export function ownedWeapon(S, id) { return S.weapons.find(w => w.id === id); }
