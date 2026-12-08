import { damageBySource } from './combat.js';
import { $, fmt } from './hud.js';
import { icon } from './icons.js';
import { t } from './i18n/index.js';
import { itemSlots } from './inventory.js';
import { renderDetail } from './resultsdetail.js';
import { isOpen, openScreen } from './screens.js';
import { WEAPON_BY_ID } from './weapons/index.js';
import { playJingle } from './audio/music.js';
import { sfx } from './audio/sfx.js';

const BEST_KEY = 'skullbonk.best';
const RECORD_DELAY = 2600;

function loadBest() {
  try { return JSON.parse(localStorage.getItem(BEST_KEY) || 'null') ?? { t: 0, kills: 0 }; } catch { return { t: 0, kills: 0 }; }
}

function saveBest(S) {
  const best = loadBest();
  const record = S.t > best.t || S.kills > best.kills;
  if (record) {
    try { localStorage.setItem(BEST_KEY, JSON.stringify({ t: Math.max(best.t, S.t), kills: Math.max(best.kills, S.kills) })); } catch { /* ignore */ }
  }
  return record;
}

function statTiles(S, souls) {
  return [
    ['hourglass', 'results.time', fmt(S.t)], ['star', 'results.level', S.lvl], ['skull', 'results.kills', S.kills],
    ['lightning', 'results.combo', S.bestCombo], ['soul', 'results.souls', '+' + souls, 'souls'],
  ].map(([ic, k, v, cls]) => `<div class="${cls ?? ''}">${icon(ic, 2)}<span>${t(k)}</span><b>${v}</b></div>`).join('');
}

function damageBars() {
  const rows = Object.entries(damageBySource).filter(([id]) => WEAPON_BY_ID[id]).sort((a, b) => b[1] - a[1]);
  const top = rows[0]?.[1] || 1;
  return rows.map(([id, dmg]) => {
    const w = WEAPON_BY_ID[id];
    return `<div class="bar"><i style="transform:scaleX(${(dmg / top).toFixed(3)})"></i><span>${icon(w.icon)}${w.name}</span><b>${Math.round(dmg).toLocaleString()}</b></div>`;
  }).join('') || '<p class="sub">—</p>';
}

// outcome: 'win' | 'lose' | 'abandon'
export function showResults(S, outcome, souls) {
  const record = saveBest(S);
  $('overTitle').textContent = t('results.' + outcome);
  $('overTitle').className = outcome;
  $('overRecord').classList.toggle('hidden', !record);
  $('overStats').innerHTML = statTiles(S, souls);
  $('overDmg').innerHTML = damageBars();
  $('overItems').innerHTML = itemSlots(S) || '<p class="sub">—</p>';
  renderDetail(S, outcome, { cause: $('overCause'), chart: $('overChart'), callText: $('overCall'), highlights: $('overHighlights'), hint: $('overHint') });
  $('continueBtn').classList.toggle('hidden', outcome !== 'win');
  $('overAltarBtn').classList.toggle('hidden', outcome === 'win');
  openScreen('over');
  playJingle(outcome === 'win' ? 'win' : 'lose');
  if (record) setTimeout(() => isOpen('over') && sfx('record'), RECORD_DELAY);
}

export function bestRecord() { return loadBest(); }
