import { applyVolumes } from './audio/engine.js';
import { confirmDialog } from './confirm.js';
import { $ } from './hud.js';
import { LANGS, setLang, t } from './i18n/index.js';
import { resetMeta } from './meta.js';
import { openScreen } from './screens.js';
import { qualityId, saveSettings, settings } from './settings.js';
import { initTabs } from './tabs.js';
import { openTutorial } from './tutorial.js';

const BEST_KEY = 'skullbonk.best';

function markSettings() {
  const mark = (attr, val) => document.querySelectorAll(`#settings [data-${attr}]`)
    .forEach(b => b.classList.toggle('on', b.dataset[attr] === String(val)));
  mark('shake', settings.shake);
  mark('calm', Number(settings.calm));
  mark('quality', qualityId());
  mark('lang', settings.lang);
  mark('music', settings.music);
  mark('sfx', settings.sfx);
}

function renderCredits() {
  $('creditList').innerHTML = t('credits.lines').map(line => `<li>${line}</li>`).join('');
}

async function resetProgress() {
  if (!await confirmDialog('settings.resetTitle', 'settings.resetDesc')) return;
  resetMeta();
  try { localStorage.removeItem(BEST_KEY); } catch { /* ignore */ }
  dispatchEvent(new Event('progressreset'));
}

export const openSettings = () => openScreen('settings');

// Settings modal, reachable from the title and the pause menu.
export function initSettingsUi(autoQuality) {
  $('langSeg').innerHTML = LANGS.map(l => `<button type="button" data-lang="${l.id}">${l.label}</button>`).join('');
  const on = (sel, fn) => document.querySelectorAll(sel).forEach(b => { b.onclick = () => { fn(b); saveSettings(); markSettings(); }; });
  on('#settings [data-music]', b => { settings.music = +b.dataset.music; applyVolumes(); });
  on('#settings [data-sfx]', b => { settings.sfx = +b.dataset.sfx; applyVolumes(); });
  on('#settings [data-shake]', b => { settings.shake = +b.dataset.shake; });
  on('#settings [data-calm]', b => { settings.calm = b.dataset.calm === '1'; });
  on('#settings [data-quality]', b => { settings.quality = b.dataset.quality === 'auto' ? null : b.dataset.quality; autoQuality.configure(); });
  on('#settings [data-lang]', b => { settings.lang = b.dataset.lang; setLang(settings.lang); });
  initTabs($('settings'), 'game');
  $('howBtn').onclick = openTutorial;
  $('creditsBtn').onclick = () => { renderCredits(); openScreen('credits'); };
  $('resetBtn').onclick = resetProgress;
  markSettings();
  autoQuality.configure();
}
