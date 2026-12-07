import { hydrateIcons, mountIcons } from './icons.js';
import { detectLang, setLang, t } from './i18n/index.js';
import { settings } from './settings.js';

// Loading screen: progress bar, rotating tips, and the failure states. Runs before main.js finishes importing three.js.
const $ = id => document.getElementById(id);
let tipTimer = 0, tipIndex = 0, shownPercent = -1;

function showTip() {
  const tips = t('boot.tips');
  $('bootTip').textContent = tips[tipIndex++ % tips.length];
}

function setBar(fraction) {
  $('bootFill').style.transform = `scaleX(${fraction})`;
}

// p is a 0..1 ratio from the loader; the bar only ever moves forward.
export function bootProgress(p) {
  window.__sbBooted = true;
  const percent = Math.max(shownPercent, Math.round(Math.min(1, Math.max(0, p)) * 100));
  if (percent === shownPercent) return;
  shownPercent = percent;
  setBar(Math.max(0.04, percent / 100));
  $('bootText').textContent = percent >= 100 ? t('boot.preparing') : t('boot.loading', { p: percent });
}

export function bootDone() {
  window.__sbBooted = true;
  clearInterval(tipTimer);
  $('boot').classList.add('done');
  document.body.classList.add('ready');
}

export function bootFail(kind) {
  window.__sbBooted = true;
  clearInterval(tipTimer);
  document.querySelectorAll('.boot-skull, .boot-bar, #bootText, #bootTip').forEach(el => el.classList.add('hidden'));
  $('bootErrorText').textContent = t(kind === 'webgl' ? 'boot.errWebgl' : 'boot.errLoad');
  $('bootError').classList.remove('hidden');
  $('bootRetry').classList.toggle('hidden', kind === 'webgl');
  $('bootRetry').onclick = () => location.reload();
}

export function hasWebGL() {
  try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; }
}

mountIcons();
hydrateIcons();
settings.lang = detectLang(settings.lang);
setLang(settings.lang);
setBar(0.04);
showTip();
tipTimer = setInterval(showTip, 2800);
