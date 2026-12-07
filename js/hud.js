import { t } from './i18n/index.js';

export const $ = id => document.getElementById(id);

const cache = {};
const el = id => cache[id] ??= document.getElementById(id);

export function fmt(t) {
  t = Math.floor(t);
  return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
}

const EASE_OUT = 'cubic-bezier(.2, .8, .2, 1)';
export function pop(node, ms = 240, scale = 1.2) {
  node.animate([{ scale }, { scale: 1 }], { duration: ms, easing: EASE_OUT });
}

const GOAL_SECONDS = 600;

const digits = text => String(text).replace(/\d/g, '<i class="digit">$&</i>');

const HP_SHAKE = [{ translate: '0 0' }, { translate: '-7px 2px' }, { translate: '6px -3px' }, { translate: '-4px 2px' }, { translate: '0 0' }];
const bright = amount => [{ filter: `brightness(${amount})` }, { filter: 'none' }];

export function hurtHud() {
  cache.hpbar ??= document.querySelector('.hpbar');
  cache.hpbar.animate(HP_SHAKE, { duration: 320 });
  el('hpfill').animate(bright(3), { duration: 240, easing: EASE_OUT });
}

export function healHud() {
  el('hpfill').animate(bright(1.9), { duration: 300, easing: EASE_OUT });
  pop(el('hpnum'), 240, 1.15);
}

export function levelHud() {
  el('xpbar').animate([{ scale: '1 2.2', transformOrigin: 'top', filter: 'brightness(2.4)' }, { scale: '1 1', transformOrigin: 'top', filter: 'none' }], { duration: 420, easing: EASE_OUT });
}

let killPopAt = 0;
function popKills() {
  const now = performance.now();
  if (now - killPopAt < 90) return;
  killPopAt = now;
  pop(el('killCount'), 160, 1.18);
}

function fill(id, frac) {
  el(id).style.transform = `scaleX(${Math.min(1, Math.max(0, frac)).toFixed(3)})`;
}

const shown = {};
function changed(key, value) {
  if (shown[key] === value) return false;
  shown[key] = value;
  return true;
}

export function updateHud(S) {
  const xp = Math.round(S.xp / S.next * 500);
  if (changed('xp', xp)) fill('xpfill', xp / 500);
  if (changed('lvl', S.lvl)) {
    el('lvl').textContent = t('hud.lv', { n: S.lvl });
    if (shown.lvlSeen) pop(el('lvl'));
    shown.lvlSeen = true;
  }
  const hp = Math.max(0, Math.ceil(S.hp)), hpFrac = Math.round(S.hp / S.maxHp * 200);
  if (changed('hpFrac', hpFrac)) fill('hpfill', hpFrac / 200);
  if (changed('hpText', hp + ' / ' + S.maxHp)) el('hpnum').innerHTML = digits(shown.hpText);
  if (changed('shield', S.shield > 0)) el('hptext').classList.toggle('shield', shown.shield);
  const sec = Math.floor(S.t);
  if (changed('sec', sec)) {
    el('timer').innerHTML = digits(fmt(sec));
    el('timer').classList.toggle('final', sec >= GOAL_SECONDS - 30 && sec < GOAL_SECONDS);
    fill('goalFill', sec / GOAL_SECONDS);
    el('goal').classList.toggle('done', sec >= GOAL_SECONDS);
  }
  if (changed('kills', S.kills)) {
    el('killCount').innerHTML = digits(S.kills);
    if (shown.killSeen) popKills();
    shown.killSeen = true;
  }
}

export function refreshHudText(S) {
  for (const k of Object.keys(shown)) delete shown[k];
  updateHud(S);
}

const BANNER_FADE = 0.25;
let bannerT = 0, bannerBig = false;
export const bigBannerShowing = () => bannerT > 0 && bannerBig;
export function showBanner(text, big = false) {
  const b = el('banner');
  b.textContent = text;
  b.classList.toggle('big', big);
  b.style.display = 'block';
  b.style.opacity = 1;
  b.animate([{ scale: 1.3, opacity: 0 }, { scale: 1, opacity: 1 }], { duration: 260, easing: EASE_OUT });
  bannerT = big ? 2.4 : 2;
  bannerBig = big;
}
export function tickBanner(dt) {
  if (bannerT <= 0) return;
  bannerT -= dt;
  if (bannerT <= 0) el('banner').style.display = 'none';
  else if (bannerT < BANNER_FADE) el('banner').style.opacity = bannerT / BANNER_FADE;
}

export function showBossBar(name) { el('bossname').textContent = name; el('boss').style.display = 'block'; document.body.classList.add('boss-on'); }
export function hideBossBar() { el('boss').style.display = 'none'; document.body.classList.remove('boss-on'); }
let bossHpShown = 1, bossFlashAt = 0;
export function setBossHp(frac) {
  fill('bossfill', frac);
  const now = performance.now();
  if (frac < bossHpShown - 0.0005 && now - bossFlashAt > 90) {
    bossFlashAt = now;
    el('bossfill').animate(bright(2.4), { duration: 140, easing: EASE_OUT });
  }
  bossHpShown = frac;
}

let xpFlashCool = 0;
const XP_FLASH = [{ filter: 'brightness(1.8)' }, { filter: 'none' }];
export function flashXp(dt) {
  if ((xpFlashCool -= dt) > 0) return;
  xpFlashCool = 0.12;
  el('xpbar').animate(XP_FLASH, 200);
}

let comboShown = false, comboOpacity = 1, comboStale = false;

function drawCombo(box, combo) {
  box.innerHTML = `<span class="n">×${digits(combo)}</span> ${t('hud.combo')}`;
  box.className = combo >= 25 ? 'tier3' : combo >= 10 ? 'tier2' : '';
  pop(box, 180, combo >= 25 ? 1.14 : combo >= 10 ? 1.11 : 1.08);
}

export function updateCombo(S, dt) {
  const box = el('combo');
  if (S.comboT > 0 && (S.comboT -= dt) <= 0) S.combo = 0;
  const visible = S.combo >= 5;
  if (visible !== comboShown) { comboShown = visible; box.style.display = visible ? 'block' : 'none'; }
  if (visible && comboStale) drawCombo(box, S.combo);
  comboStale = false;
  if (!visible) return;
  const opacity = Math.round(Math.min(1, S.comboT * 1.5) * 20) / 20;
  if (opacity !== comboOpacity) { comboOpacity = opacity; box.style.opacity = opacity; }
}

export function bumpCombo(S) {
  S.combo++;
  S.comboT = 2;
  S.bestCombo = Math.max(S.bestCombo, S.combo);
  comboStale = true;
}
