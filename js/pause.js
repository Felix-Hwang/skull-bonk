import { confirmDialog } from './confirm.js';
import { $, fmt } from './hud.js';
import { icon } from './icons.js';
import { t } from './i18n/index.js';
import { itemSlots, weaponSlots } from './inventory.js';
import { anyOpen, closeScreen, isOpen, openScreen, registerScreen, setBackFallback, setBackGuard, top } from './screens.js';
import { openSettings } from './settingsui.js';
import { S } from './state.js';
import { openTutorial } from './tutorial.js';

let canPause = () => false;

function snapshot() {
  const rows = [
    ['hourglass', 'results.time', fmt(S.t)],
    ['star', 'results.level', S.lvl],
    ['skull', 'results.kills', S.kills],
    ['heart', 'HP', `${Math.max(0, Math.ceil(S.hp))}/${S.maxHp}`],
  ];
  return rows.map(([ic, key, value]) => `<div>${icon(ic)}<span class="lab">${key === 'HP' ? 'HP' : t(key)}</span><b>${value}</b></div>`).join('');
}

function renderPause() {
  $('pauseStats').innerHTML = snapshot();
  $('pauseLoadout').innerHTML = weaponSlots(S) + itemSlots(S);
}

function openPause() {
  if (!canPause() || anyOpen()) return;
  renderPause();
  openScreen('pause');
}

function togglePause() {
  if (top() === 'pause') closeScreen('pause');
  else openPause();
}

async function abandon(onAbandon) {
  if (await confirmDialog('pause.abandonTitle', 'pause.abandonDesc')) onAbandon();
}

// Pause menu: HUD button, ESC / P / phone back, and automatic pause when the tab loses focus.
export function initPause({ isPlaying, onAbandon }) {
  canPause = isPlaying;
  registerScreen('pause');
  $('pauseBtn').onclick = openPause;
  $('resumeBtn').onclick = () => closeScreen('pause');
  $('pauseSettings').onclick = openSettings;
  $('pauseHow').onclick = () => openTutorial();
  $('abandonBtn').onclick = () => abandon(onAbandon);
  addEventListener('keydown', e => { if (e.code === 'KeyP' && !e.repeat) togglePause(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) openPause(); });
  addEventListener('blur', openPause);
  addEventListener('langchange', () => { if (isOpen('pause')) renderPause(); });
  setBackGuard(isPlaying);
  setBackFallback(() => {
    if (!canPause() || anyOpen()) return false;
    openPause();
    return true;
  });
}
