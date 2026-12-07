import { icon } from './icons.js';
import { fmt } from './hud.js';
import { t } from './i18n/index.js';
import { BOSS, TYPES } from './enemies/types.js';
import { dangerChart } from './resultschart.js';
import { runlog } from './runlog.js';
import { WEAPON_BY_ID } from './weapons/index.js';
import { damageBySource } from './combat.js';

const TOP_SOURCES = 3;
const HINTS = new Set(['boss', 'ghost', 'orc', 'troll', 'golem', 'dullahan', 'spores']);

const monster = id => TYPES.find(T => T.id === id);

export function sourceName(src) {
  if (src === 'boss') return t('boss.name');
  if (src === 'spores') return t('results.spores');
  return monster(src) ? t(`monster.${src}`) : t('results.unknown');
}

function portrait(src) {
  const id = src === 'boss' ? BOSS.id : monster(src)?.id;
  return id ? `<img src="img/monsters/${id}.png" alt="">` : icon('drop', 4);
}

function topSources() {
  const rows = Object.entries(runlog.hits).sort((a, b) => b[1].dmg - a[1].dmg).slice(0, TOP_SOURCES);
  const sum = Object.values(runlog.hits).reduce((a, r) => a + r.dmg, 0) || 1;
  return rows.map(([src, r]) => `<div class="bar"><i style="transform:scaleX(${(r.dmg / sum).toFixed(3)})"></i>
    <span>${sourceName(src)}</span><b>${Math.round(r.dmg / sum * 100)}%</b></div>`).join('');
}

export function causeCard(S) {
  const k = runlog.killer;
  if (!k) return '';
  const where = k.region ? t('results.causeIn', { region: t(`region.${k.region}`) }) : '';
  return `<div class="cause-main">${portrait(k.src)}<div>
    <h4>${t('results.cause')}</h4><b>${sourceName(k.src)}</b>
    <p>${t('results.causeLine', { time: fmt(k.t), dmg: Math.round(k.dmg) })} ${where}</p></div></div>
    <div class="cause-src">${topSources()}</div>`;
}

function closeCallText(S) {
  const c = runlog.closest;
  if (!c.src) return t('results.noDamage');
  return t('results.closeCallLine', { pct: Math.max(1, Math.round(c.f * 100)), time: fmt(c.t), src: sourceName(c.src) });
}

function tile(ic, label, value) {
  return `<div>${icon(ic, 2)}<span>${label}</span><b>${value}</b></div>`;
}

function highlightTiles(S) {
  const big = runlog.bigHit, w = big && WEAPON_BY_ID[big.src];
  const top = Object.entries(damageBySource).filter(([id]) => WEAPON_BY_ID[id]).sort((a, b) => b[1] - a[1])[0];
  return [
    big && tile(w?.icon ?? 'sword', t(big.crit ? 'results.bigHitCrit' : 'results.bigHit'), Math.round(big.dmg).toLocaleString()),
    tile('skull', t('results.peakKills'), runlog.peakKills),
    tile('crown', t('results.bosses'), S.bossKills),
    tile('chest', t('results.chests'), runlog.chests),
    top && tile(WEAPON_BY_ID[top[0]].icon, t('results.topWeapon'), WEAPON_BY_ID[top[0]].name),
  ].filter(Boolean).join('');
}

function hintText(outcome) {
  if (outcome !== 'lose' || !runlog.killer) return '';
  const src = runlog.killer.src;
  return t(`results.hint.${HINTS.has(src) ? src : 'default'}`);
}

// Fills the cause card, danger chart, highlights and hint on the results sheet.
export function renderDetail(S, outcome, els) {
  const lose = outcome === 'lose' && runlog.killer;
  els.cause.classList.toggle('hidden', !lose);
  els.cause.innerHTML = lose ? causeCard(S) : '';
  els.chart.innerHTML = dangerChart(S, outcome);
  els.callText.textContent = closeCallText(S);
  els.highlights.innerHTML = highlightTiles(S);
  const hint = hintText(outcome);
  els.hint.classList.toggle('hidden', !hint);
  els.hint.textContent = hint;
}
