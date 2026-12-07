import { focusInitial } from './focus.js';
import { $ } from './hud.js';
import { icon } from './icons.js';
import { t } from './i18n/index.js';
import { closeScreen, isOpen, openScreen } from './screens.js';
import { S, U } from './state.js';
import { MAX_LEVEL, MAX_SLOTS, ownedWeapon, WEAPON_BY_ID, WEAPONS } from './weapons/index.js';

const STATS = [
  { id: 'might', icon: 'fist', f: () => { U.might += 0.1; } },
  { id: 'rate', icon: 'hourglass', ok: () => U.rate < 3, f: () => { U.rate *= 1.08; } },
  { id: 'speed', icon: 'boots', ok: () => U.speed < 12, f: () => { U.speed *= 1.08; } },
  { id: 'vital', icon: 'heart', f: () => { S.maxHp += 20; S.hp = S.maxHp; } },
  { id: 'magnet', icon: 'swirl', ok: () => U.magnet < 12, f: () => { U.magnet *= 1.25; } },
  { id: 'heal', icon: 'milk', ok: () => S.hp < S.maxHp, f: () => { S.hp = Math.min(S.maxHp, S.hp + S.maxHp * 0.5); } },
];

const statName = s => t(`stat.${s.id}.name`);
const statDesc = s => t(`stat.${s.id}.desc`);

function candidates() {
  const list = [];
  for (const w of S.weapons) {
    const def = WEAPON_BY_ID[w.id];
    if (w.lv < MAX_LEVEL) list.push({ key: 'w:' + w.id, weight: 3, icon: def.icon, t: def.name, tag: t('levelup.tagLv', { n: w.lv + 1 }), lv: w.lv + 1,
      d: def.desc(w.lv + 1), f: () => { w.lv++; } });
  }
  if (S.weapons.length < MAX_SLOTS) for (const def of WEAPONS) {
    if (ownedWeapon(S, def.id)) continue;
    list.push({ key: 'w:' + def.id, weight: 2.5, icon: def.icon, t: def.name, tag: t('levelup.tagNew'), kind: 'new', lv: 1,
      d: def.desc(1), f: () => { S.weapons.push({ id: def.id, lv: 1, evo: false }); } });
  }
  for (const s of STATS) if (!s.ok || s.ok()) list.push({ key: 's:' + s.id, weight: 1, icon: s.icon, t: statName(s), tag: t('levelup.tagStat'), kind: 'stat', d: statDesc(s), f: s.f });
  const open = list.filter(o => !S.banished.has(o.key));
  return open.length ? open : [{ key: 'fallback', weight: 1, icon: STATS[0].icon, t: statName(STATS[0]), tag: t('levelup.tagStat'), kind: 'stat', d: statDesc(STATS[0]), f: STATS[0].f }];
}

function pick(list, n) {
  const out = [], pool = [...list];
  while (out.length < n && pool.length) {
    let r = Math.random() * pool.reduce((a, o) => a + o.weight, 0), i = 0;
    while ((r -= pool[i].weight) > 0) i++;
    out.push(pool.splice(i, 1)[0]);
  }
  return out;
}

// Weapon level track: filled levels, then the one this card would add.
function pips(lv) {
  if (!lv) return '';
  const cells = Array.from({ length: MAX_LEVEL }, (_, i) => `<u class="${i < lv - 1 ? 'on' : i === lv - 1 ? 'next' : ''}"></u>`);
  return `<span class="lvpips">${cells.join('')}</span>`;
}

function card(o, index, onChoose) {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = 'card pick ' + (o.kind ?? 'up');
  b.style.animationDelay = index * 0.07 + 's';
  b.innerHTML = `<i class="keycap key">${index + 1}</i><span class="tag">${o.tag}</span><span class="ic">${icon(o.icon, 3)}</span><span class="t">${o.t}</span><span class="d">${o.d}</span>${pips(o.lv)}`;
  b.onclick = () => onChoose(o);
  return b;
}

const KEY_INDEX = { Digit1: 0, Digit2: 1, Digit3: 2, Numpad1: 0, Numpad2: 1, Numpad3: 2 };

function pickByKey(e) {
  if (e.repeat || !isOpen('levelup') || !(e.code in KEY_INDEX)) return;
  const card = $('cards').children[KEY_INDEX[e.code]];
  if (card) card.click();
}

addEventListener('keydown', pickByKey);

export function showLevelUp(onPick) {
  let banishMode = false;
  const draw = () => {
    const cards = $('cards');
    cards.innerHTML = '';
    cards.classList.toggle('banish', banishMode);
    $('banishHint').classList.toggle('hidden', !banishMode);
    pick(candidates(), 3).forEach((o, i) => cards.appendChild(card(o, i, choose)));
    $('rerollBtn').innerHTML = icon('dice') + t('levelup.reroll', { n: S.rerolls });
    $('rerollBtn').disabled = S.rerolls <= 0;
    $('banishBtn').innerHTML = banishMode ? t('levelup.banishCancel') : icon('ban') + t('levelup.banish', { n: S.banishes });
    $('banishBtn').disabled = S.banishes <= 0 && !banishMode;
    if (isOpen('levelup') && !$('levelup').contains(document.activeElement)) focusInitial($('levelup'));
  };
  const choose = o => {
    if (banishMode) { S.banished.add(o.key); S.banishes--; banishMode = false; draw(); return; }
    o.f();
    closeScreen('levelup');
    onPick();
  };
  $('rerollBtn').onclick = () => { if (S.rerolls > 0) { S.rerolls--; banishMode = false; draw(); } };
  $('banishBtn').onclick = () => { banishMode = !banishMode; draw(); };
  draw();
  openScreen('levelup');
}
