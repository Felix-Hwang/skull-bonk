import { CODEX_MONSTERS } from './enemies/types.js';
import { $ } from './hud.js';
import { icon } from './icons.js';
import { t } from './i18n/index.js';
import { ITEMS, RARITY } from './items.js';
import { ALTAR, altarLevel, altarPrice, buyAltar, canAfford, getMeta } from './meta.js';
import { focusInitial } from './focus.js';
import { openScreen } from './screens.js';
import { initTabs, selectTab } from './tabs.js';
import { transit } from './transition/index.js';
import { WEAPONS } from './weapons/index.js';

const EVO_COLOR = RARITY.at(-1).color;
const evolutions = () => WEAPONS.filter(w => w.evo);

function codexCounts() {
  const { codex } = getMeta();
  return {
    monsters: [codex.m.length, CODEX_MONSTERS.length],
    weapons: [codex.w.length + codex.e.length, WEAPONS.length + evolutions().length],
    items: [codex.i.length, ITEMS.length],
  };
}

export function codexProgress() {
  const rows = Object.values(codexCounts());
  return { seen: rows.reduce((a, r) => a + r[0], 0), total: rows.reduce((a, r) => a + r[1], 0) };
}

export function refreshSouls() {
  const souls = getMeta().souls;
  $('souls').textContent = souls;
  $('altarSouls').textContent = souls;
  $('altarDot').classList.toggle('hidden', !canAfford());
  const { seen, total } = codexProgress();
  $('codexMini').textContent = `${seen}/${total}`;
}

function pips(lv, max) {
  return `<span class="lvpips">${Array.from({ length: max }, (_, i) => `<u class="${i < lv ? 'on' : ''}"></u>`).join('')}</span>`;
}

function priceTag(maxed, can, price) {
  if (maxed) return t('altar.max');
  return `<span>${t(can ? 'altar.buy' : 'altar.short')}</span><b>${icon('soul')}${price}</b>`;
}

function altarCard(a, souls) {
  const lv = altarLevel(a.id), maxed = lv >= a.max, price = altarPrice(a), can = !maxed && souls >= price;
  return `<button type="button" class="card alt${maxed ? ' max' : can ? ' can' : ' locked'}" data-id="${a.id}" aria-disabled="${!can}">
    <span class="ic">${icon(a.icon, 2)}</span><span class="t">${a.name}${pips(lv, a.max)}</span>
    <span class="d">${a.desc(Math.max(1, lv + (maxed ? 0 : 1)))}</span>
    <span class="p">${priceTag(maxed, can, price)}</span></button>`;
}

function renderAltar(focusId) {
  refreshSouls();
  const souls = getMeta().souls;
  $('altarList').innerHTML = ALTAR.map(a => altarCard(a, souls)).join('');
  $('altarList').querySelectorAll('.alt').forEach(b => { b.onclick = () => { if (buyAltar(b.dataset.id)) renderAltar(b.dataset.id); }; });
  if (focusId) focusAfterBuy(focusId);
}

function focusAfterBuy(id) {
  const card = $('altarList').querySelector(`[data-id="${id}"]`);
  if (card) card.focus();
  else focusInitial($('altar'));
}

function codexCell({ seen, art, name, desc, color }) {
  const text = seen && desc ? `<small>${desc}</small>` : '';
  return `<div class="cx${seen ? '' : ' unseen'}" tabindex="0" style="--rc:${color || 'var(--indigo)'}"><span class="art">${seen ? art : '?'}</span><b>${seen ? name : t('codex.unknown')}</b>${text}</div>`;
}

const portrait = id => `<img src="img/monsters/${id}.png" alt="" width="256" height="256">`;

function monsterCells(codex) {
  return CODEX_MONSTERS.map(T => codexCell({ seen: codex.m.includes(T.id), art: portrait(T.id), name: T.name }));
}

function weaponCells(codex) {
  return [
    ...WEAPONS.map(w => codexCell({ seen: codex.w.includes(w.id), art: icon(w.icon, 3), name: w.name, desc: w.desc(1) })),
    ...evolutions().map(w => codexCell({ seen: codex.e.includes(w.id), art: icon('star', 3), name: w.evo.name, desc: w.evo.desc, color: EVO_COLOR })),
  ];
}

function itemCells(codex) {
  return ITEMS.map(it => codexCell({ seen: codex.i.includes(it.id), art: icon(it.icon, 3), name: it.name, desc: it.desc, color: RARITY[it.rarity].color }));
}

function renderCodex() {
  const { codex } = getMeta();
  $('codexMonsters').innerHTML = monsterCells(codex).join('');
  $('codexWeapons').innerHTML = weaponCells(codex).join('');
  $('codexItems').innerHTML = itemCells(codex).join('');
  for (const [name, [seen, total]] of Object.entries(codexCounts())) $('codex').querySelector(`[data-tab="${name}"] .n`).textContent = `${seen}/${total}`;
  const { seen, total } = codexProgress();
  $('codexCount').textContent = t('ui.codexCount', { n: seen, total });
}

export function openAltar() { renderAltar(); openScreen('altar'); }

export function openCodex() {
  renderCodex();
  selectTab($('codex'), 'monsters');
  openScreen('codex');
}

export function initMetaUi() {
  refreshSouls();
  initTabs($('codex'), 'monsters');
  $('altarBtn').onclick = () => transit('crystals', openAltar);
  $('codexBtn').onclick = () => transit('crystals', openCodex);
}
