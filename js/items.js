import { localize, t } from './i18n/index.js';

// Chest items. rarity: 0 common, 1 rare, 2 epic, 3 legendary.
export const RARITY = [
  { id: 'common', color: '#C9C6EE', fx: [1.6, 1.5, 1.3], weight: 60 },
  { id: 'rare', color: '#8F8AD6', fx: [0.5, 1.2, 2.4], weight: 28 },
  { id: 'epic', color: '#FF653F', fx: [1.4, 0.5, 2.2], weight: 10 },
  { id: 'legendary', color: '#FFC85C', fx: [2.2, 1.5, 0.35], weight: 2 },
];

export const ITEMS = [
  { id: 'hammer', icon: 'hammer', rarity: 0, max: 10, apply: U => { U.might *= 1.15; } },
  { id: 'hourglass', icon: 'hourglass', rarity: 0, max: 8, apply: U => { U.rate *= 1.12; } },
  { id: 'fang', icon: 'fang', rarity: 0, max: 8, apply: U => { U.crit += 0.08; } },
  { id: 'charm', icon: 'drop', rarity: 1, max: 6, apply: U => { U.critDmg += 0.3; } },
  { id: 'boots', icon: 'boots', rarity: 0, max: 6, apply: U => { U.speed *= 1.1; } },
  { id: 'magnet', icon: 'magnet', rarity: 0, max: 6, apply: U => { U.magnet *= 1.3; } },
  { id: 'thickbone', icon: 'thickbone', rarity: 0, max: 10, apply: (U, S) => { S.maxHp += 20; S.hp += 20; } },
  { id: 'shield', icon: 'shield', rarity: 1, max: 5, apply: U => { U.armor = 1 - (1 - U.armor) * 0.92; } },
  { id: 'shroom', icon: 'shroom', rarity: 1, max: 6, apply: U => { U.regen += 0.5; } },
  { id: 'vamp', icon: 'vampfang', rarity: 1, max: 5, apply: U => { U.lifesteal += 0.01; } },
  { id: 'scholar', icon: 'scholar', rarity: 0, max: 8, apply: U => { U.xpMul *= 1.15; } },
  { id: 'dice', icon: 'dice', rarity: 1, max: 5, apply: U => { U.luck += 1; } },
  { id: 'potion', icon: 'potion', rarity: 1, max: 6, apply: U => { U.area *= 1.15; } },
  { id: 'arrowhead', icon: 'arrowhead', rarity: 1, max: 4, apply: U => { U.pierce += 1; } },
  { id: 'twin', icon: 'bones', rarity: 2, max: 3, apply: U => { U.amount += 1; } },
  { id: 'glove', icon: 'glove', rarity: 0, max: 5, apply: U => { U.knock *= 1.4; } },
  { id: 'cape', icon: 'feather', rarity: 2, max: 2, apply: U => { U.extraJumps += 1; } },
  { id: 'thorns', icon: 'cactus', rarity: 2, max: 4, apply: U => { U.thorns += 15; } },
  { id: 'boomskull', icon: 'skullbomb', rarity: 3, max: 3, apply: U => { U.explodeChance += 0.1; } },
  { id: 'frost', icon: 'frost', rarity: 3, max: 3, apply: U => { U.freezeChance += 0.08; } },
];

for (const r of RARITY) Object.defineProperty(r, 'name', { get: () => t(`rarity.${r.id}`) });
for (const it of ITEMS) localize(it, 'item');

export const ITEM_BY_ID = Object.fromEntries(ITEMS.map(i => [i.id, i]));

// Rolls a rarity (luck shifts weight from common to the others), then an item of that rarity not yet maxed.
export function rollItem(S, luck) {
  const w = RARITY.map((r, i) => i === 0 ? Math.max(10, r.weight - luck * 8) : r.weight * (1 + luck * 0.35));
  for (let tries = 0; tries < 10; tries++) {
    let r = Math.random() * w.reduce((a, b) => a + b, 0), rarity = 0;
    while ((r -= w[rarity]) > 0) rarity++;
    const pool = ITEMS.filter(it => it.rarity === rarity && (S.items[it.id] || 0) < it.max);
    if (pool.length) return pool[Math.floor(Math.random() * pool.length)];
  }
  const any = ITEMS.filter(it => (S.items[it.id] || 0) < it.max);
  return any.length ? any[Math.floor(Math.random() * any.length)] : null;
}

export function grantItem(S, U, item) {
  S.items[item.id] = (S.items[item.id] || 0) + 1;
  item.apply(U, S);
}
