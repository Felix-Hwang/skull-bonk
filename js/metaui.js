import { CODEX_MONSTERS } from './enemies/types.js';
import { $ } from './hud.js';
import { icon } from './icons.js';
import { t } from './i18n/index.js';
import { ITEMS, RARITY } from './items.js';
import { ALTAR, altarLevel, altarPrice, buyAltar, canAfford, getMeta } from './meta.js';
import { focusInitial } from './focus.js';
import { openScreen } from './screens.js';
import { WEAPONS } from './weapons/index.js';

const EVO_COLOR = RARITY.at(-1).color;

export function codexProgress() {
  const { codex } = getMeta();
  const total = CODEX_MONSTERS.length + WEAPONS.length + WEAPONS.filter(w => w.evo).length + ITEMS.length;
  const seen = codex.m.length + codex.w.length + codex.e.length + codex.i.length;
  return { seen, total };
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

function altarCard(a, souls) {
  const lv = altarLevel(a.id), maxed = lv >= a.max, price = altarPrice(a), can = !maxed && souls >= price;
  return `<button type="button" class="card alt${maxed ? ' max' : can ? ' can' : ' locked'}" data-id="${a.id}" aria-disabled="${!can}">
    <span class="ic">${icon(a.icon, 2)}</span><span class="t">${a.name}${pips(lv, a.max)}</span>
    <span class="d">${a.desc(Math.max(1, lv + (maxed ? 0 : 1)))}</span>
    <span class="p">${maxed ? t('altar.max') : icon('soul') + price}</span></button>`;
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

function codexCell(seen, art, name, color) {
  return `<div class="cx${seen ? '' : ' unseen'}" tabindex="0" style="--rc:${color || 'var(--indigo)'}"><span class="art">${seen ? art : '?'}</span><b>${seen ? name : t('codex.unknown')}</b></div>`;
}

const portrait = id => `<img src="img/monsters/${id}.png" alt="" width="256" height="256">`;

function renderCodex() {
  const { codex } = getMeta();
  $('codexMonsters').innerHTML = CODEX_MONSTERS.map(T => codexCell(codex.m.includes(T.id), portrait(T.id), T.name)).join('');
  $('codexWeapons').innerHTML = WEAPONS.map(w => codexCell(codex.w.includes(w.id), icon(w.icon, 3), w.name)).join('')
    + WEAPONS.filter(w => w.evo).map(w => codexCell(codex.e.includes(w.id), icon('star', 3), w.evo.name, EVO_COLOR)).join('');
  $('codexItems').innerHTML = ITEMS.map(it => codexCell(codex.i.includes(it.id), icon(it.icon, 3), it.name, RARITY[it.rarity].color)).join('');
  const { seen, total } = codexProgress();
  $('codexCount').textContent = t('ui.codexCount', { n: seen, total });
}

export function openAltar() { renderAltar(); openScreen('altar'); }
export function openCodex() { renderCodex(); openScreen('codex'); }

export function initMetaUi() {
  refreshSouls();
  $('altarBtn').onclick = openAltar;
  $('codexBtn').onclick = openCodex;
}
