import { t } from './i18n/index.js';

// Persistent progression between runs: soul shards, altar upgrades, codex of things seen.
const KEY = 'skullbonk.meta';

export const ALTAR = [
  { id: 'hp', icon: 'heart', val: lv => lv * 10, max: 5, cost: 20, apply: (S, U, lv) => { S.maxHp += lv * 10; S.hp = S.maxHp; } },
  { id: 'might', icon: 'fist', val: lv => lv * 5, max: 5, cost: 25, apply: (S, U, lv) => { U.might *= 1 + lv * 0.05; } },
  { id: 'speed', icon: 'boots', val: lv => lv * 3, max: 5, cost: 20, apply: (S, U, lv) => { U.speed *= 1 + lv * 0.03; } },
  { id: 'magnet', icon: 'swirl', val: lv => lv * 10, max: 3, cost: 15, apply: (S, U, lv) => { U.magnet *= 1 + lv * 0.1; } },
  { id: 'reroll', icon: 'dice', val: lv => lv, max: 3, cost: 30, apply: (S, U, lv) => { S.rerolls += lv; } },
  { id: 'luck', icon: 'clover', val: lv => lv, max: 3, cost: 40, apply: (S, U, lv) => { U.luck += lv; } },
  { id: 'pick', icon: 'dagger', val: () => 0, max: 1, cost: 60, apply: () => {} },
  { id: 'revive', icon: 'sparkle', val: () => 0, max: 1, cost: 100, apply: (S) => { S.revives = 1; } },
];
for (const a of ALTAR) {
  Object.defineProperty(a, 'name', { get: () => t(`altar.${a.id}.name`) });
  a.desc = lv => t(`altar.${a.id}.desc`, { v: a.val(lv) });
}

const freshMeta = () => ({ souls: 0, up: {}, codex: { m: [], i: [], w: [], e: [] }, startWeapon: 'bone' });

// Saves from older versions can lack codex lists, so merge those one level down.
function loadMeta() {
  const fresh = freshMeta();
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || '{}');
    return { ...fresh, ...saved, codex: { ...fresh.codex, ...saved.codex } };
  } catch { return fresh; }
}

const meta = loadMeta();

export const getMeta = () => meta;
export const altarLevel = id => meta.up[id] || 0;

export function saveMeta() {
  try { localStorage.setItem(KEY, JSON.stringify(meta)); } catch { /* private mode: progress lasts for this visit */ }
}

export function buyAltar(id) {
  const a = ALTAR.find(x => x.id === id), lv = altarLevel(id), price = a.cost * (lv + 1);
  if (lv >= a.max || meta.souls < price) return false;
  meta.souls -= price;
  meta.up[id] = lv + 1;
  saveMeta();
  return true;
}

export const altarPrice = a => a.cost * (altarLevel(a.id) + 1);

export function applyMeta(S, U) {
  S.revives = 0;
  for (const a of ALTAR) { const lv = altarLevel(a.id); if (lv) a.apply(S, U, lv); }
  if (altarLevel('pick') && meta.startWeapon) S.weapons[0].id = meta.startWeapon;
}

export function soulsFor(S) {
  return Math.floor(S.kills / 25 + S.t / 20 + S.bossKills * 15 + (S.won ? 50 : 0));
}

export function bankSouls(n) { meta.souls += n; saveMeta(); }

export const canAfford = () => ALTAR.some(a => altarLevel(a.id) < a.max && meta.souls >= altarPrice(a));

export function resetMeta() {
  Object.assign(meta, freshMeta());
  saveMeta();
}

// kind: 'm' monster, 'i' item, 'w' weapon, 'e' evolution.
export function discover(kind, id) {
  const list = meta.codex[kind];
  if (list.includes(id)) return;
  list.push(id);
  saveMeta();
}
