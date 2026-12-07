import { t } from '../i18n/index.js';

// Ten enemy tiers. Tier n unlocks at (n-1) minutes. `tint` is only used while a monster
// still renders with the goblin placeholder model; `mass` scales knockback resistance.
export const TYPES = [
  { id: 'slime', icon: 'slime', hp: 10, spd: 2.6, dmg: 5, scale: 0.8, xp: 1, mass: 0.8, behavior: 'hop',
    region: 'forest', tint: [0.45, 1.4, 0.5], debris: [0.35, 0.85, 0.35], glow: [0.6, 2, 0.6], death: 'jelly' },
  { id: 'bat', icon: 'bat', hp: 8, spd: 5.0, dmg: 5, scale: 0.85, xp: 1, mass: 0.5, behavior: 'fly', flying: true,
    region: 'forest', tint: [0.7, 0.45, 1.1], debris: [0.3, 0.22, 0.35], glow: [1.2, 0.5, 2], death: 'bone' },
  { id: 'goblin', icon: 'goblin', hp: 18, spd: 3.5, dmg: 7, scale: 0.95, xp: 1, mass: 1, behavior: 'chase',
    region: 'highlands', tint: [1, 1, 1], debris: [0.45, 0.65, 0.3], glow: [1.6, 1.5, 1.3], death: 'bone' },
  { id: 'mushroom', icon: 'shroom', hp: 30, spd: 2.8, dmg: 8, scale: 1.0, xp: 2, mass: 1.2, behavior: 'chase', deathCloud: true,
    region: 'forest', tint: [1.4, 0.55, 0.5], debris: [0.85, 0.3, 0.3], glow: [2, 0.6, 0.5], death: 'jelly' },
  { id: 'troll', icon: 'troll', hp: 80, spd: 2.6, dmg: 12, scale: 1.45, xp: 3, mass: 2.2, behavior: 'chase', eliteBehavior: 'charge', regen: 0.03,
    region: 'swamp', tint: [0.55, 0.95, 0.9], debris: [0.4, 0.6, 0.55], glow: [0.6, 2, 1.6], death: 'stone' },
  { id: 'zombie', icon: 'zombie', hp: 50, spd: 2.2, dmg: 10, scale: 1.1, xp: 2, mass: 1.1, behavior: 'chase', horde: [5, 8], revive: 0.3,
    region: 'swamp', tint: [0.6, 0.85, 0.55], debris: [0.4, 0.5, 0.35], glow: [0.8, 1.8, 0.6], death: 'smoke' },
  { id: 'ghost', icon: 'ghost', hp: 45, spd: 3.8, dmg: 10, scale: 1.2, xp: 3, mass: 0.7, behavior: 'haunt', flying: true,
    region: 'swamp', tint: [1.2, 1.4, 1.8], debris: [0.7, 0.8, 1], glow: [1.2, 1.6, 2.4], death: 'soul' },
  { id: 'orc', icon: 'orc', hp: 140, spd: 2.4, dmg: 16, scale: 1.35, xp: 5, mass: 3.3, behavior: 'charge',
    region: 'castle', tint: [0.55, 0.75, 0.4], debris: [0.35, 0.45, 0.25], glow: [1, 1.8, 0.6], death: 'bone' },
  { id: 'golem', icon: 'golem', hp: 260, spd: 1.8, dmg: 22, scale: 1.8, xp: 8, mass: 8, behavior: 'slam',
    region: 'highlands', tint: [0.75, 0.72, 0.7], debris: [0.5, 0.48, 0.46], glow: [1.8, 1.4, 0.8], death: 'stone' },
  { id: 'dullahan', icon: 'knight', hp: 400, spd: 3.2, dmg: 25, scale: 1.3, xp: 12, mass: 4, behavior: 'knight',
    region: 'castle', tint: [0.4, 0.38, 0.55], debris: [0.25, 0.25, 0.3], glow: [1.4, 0.5, 2.2], death: 'soul' },
];

for (const T of TYPES) Object.defineProperty(T, 'name', { get: () => t(`monster.${T.id}`) });

export const BOSS = { id: 'goblin_king', get name() { return t('boss.name'); } };
export const CODEX_MONSTERS = [...TYPES, BOSS];

export const ELITE_CHANCE = 0.03;
export const ELITE = { hp: 4, scale: 1.3, tint: [1.9, 1.5, 0.5] };
export const TIER_SECONDS = 60;
// Spawn speed grows from 1x to 1.35x over the first ten minutes.
export const SPEED_GROWTH = 0.35, SPEED_RAMP = 600;

export function unlockedTiers(t) {
  return Math.min(TYPES.length, 1 + Math.floor(t / TIER_SECONDS));
}

// Newest tier 50%, the one before 30%, the rest share 20%; native monsters of the region count double.
export function pickType(t, region) {
  const top = unlockedTiers(t);
  const w = new Float32Array(top);
  for (let i = 0; i < top; i++) {
    w[i] = i === top - 1 ? 0.5 : i === top - 2 ? 0.3 : 0.2 / Math.max(1, top - 2);
    if (top === 1) w[i] = 1;
    if (region && TYPES[i].region === region) w[i] *= 2;
  }
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < top; i++) if ((r -= w[i]) <= 0) return i;
  return top - 1;
}
