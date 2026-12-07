import { arrowFocus, focusInitial } from './focus.js';
import { $, fmt } from './hud.js';
import { icon } from './icons.js';
import { getLang, LANGS, t } from './i18n/index.js';
import { altarLevel, getMeta, saveMeta } from './meta.js';
import { refreshSouls } from './metaui.js';
import { bestRecord } from './results.js';
import { anyOpen, closeScreen, openScreen, registerScreen } from './screens.js';
import { openSettings } from './settingsui.js';
import { needsTutorial, openTutorial } from './tutorial.js';
import { WEAPONS } from './weapons/index.js';

function refreshTitle() {
  const best = bestRecord();
  $('bestText').textContent = best.t > 0 ? t('ui.best', { t: fmt(best.t), k: best.kills }) : t('ui.bestNone');
  $('langName').textContent = LANGS.find(l => l.id === getLang())?.label ?? '';
  refreshSouls();
}

function renderPrepare() {
  const meta = getMeta();
  $('prepareList').innerHTML = WEAPONS.map(w => `<button type="button" class="card${meta.startWeapon === w.id ? ' on' : ''}" data-id="${w.id}"${meta.startWeapon === w.id ? ' data-autofocus' : ''}>
    <span class="ic">${icon(w.icon, 3)}</span><span class="t">${w.name}</span><span class="d">${w.desc(1)}</span></button>`).join('');
  $('prepareList').querySelectorAll('.card').forEach(b => {
    b.onclick = () => { meta.startWeapon = b.dataset.id; saveMeta(); renderPrepare(); $('prepareList').querySelector(`[data-id="${meta.startWeapon}"]`).focus(); };
  });
}

function openPrepare(onGo) {
  renderPrepare();
  $('prepareGo').onclick = () => { closeScreen('prepare'); onGo(); };
  openScreen('prepare');
}

// Play button: first-run how-to card, then the start-weapon pick once the altar unlocks it, then the run.
function startFlow(onStart) {
  const go = () => (altarLevel('pick') ? openPrepare(onStart) : onStart());
  if (needsTutorial()) openTutorial(go);
  else go();
}

export function showTitle() {
  refreshTitle();
  $('title').classList.remove('hidden');
  document.body.classList.add('on-title');
  if (!anyOpen()) focusInitial($('title'));
}

export function hideTitle() {
  $('title').classList.add('hidden');
  document.body.classList.remove('on-title');
}

export function initTitle(onStart) {
  registerScreen('prepare');
  $('playBtn').onclick = () => startFlow(onStart);
  $('titleSettings').onclick = openSettings;
  $('langChip').onclick = openSettings;
  addEventListener('keydown', e => {
    if (!$('title').classList.contains('hidden') && !anyOpen()) arrowFocus(e, $('title'));
  });
  addEventListener('langchange', refreshTitle);
  addEventListener('progressreset', refreshTitle);
}
