import { initAudio } from './audio/index.js';
import { sfx } from './audio/sfx.js';
import { loadAssets } from './assets.js';
import { bootDone, bootFail, bootProgress, hasWebGL } from './boot.js';
import { createAutoQuality } from './autoquality.js';
import { createBoss } from './boss.js';
import { createChests } from './chests.js';
import { createCountdown } from './countdown.js';
import { updateChestArrows } from './chestui.js';
import { resetCombat, tickCombat } from './combat.js';
import { clearDmgNums, initDmgNums, resetDmgBudget, updateDmgNums } from './dmgnums.js';
import { createEnemies } from './enemies/index.js';
import { createShots } from './enemies/shots.js';
import { createEvents } from './events.js';
import { createFlow } from './flow.js';
import { createAmbient } from './fx/ambient.js';
import { clearFx, fx, initFx, updateFx, warmFx } from './fx/index.js';
import { createPost } from './fx/post.js';
import { initFireworkBurst } from './fx/celebrate.js';
import { resetFrameBudgets } from './fx/presets.js';
import { resetShake } from './fx/shake.js';
import { resetTime, tickTime } from './fx/time.js';
import { $, hideBossBar, refreshHudText, showBanner, tickBanner, updateCombo, updateHud } from './hud.js';
import { t } from './i18n/index.js';
import { initInput, input, isTouch, readMove } from './input.js';
import { renderInventory } from './inventory.js';
import { applyMeta, bankSouls, soulsFor } from './meta.js';
import { initMetaUi, openAltar, refreshSouls } from './metaui.js';
import { createMinimap } from './minimap.js';
import { initPause } from './pause.js';
import { createPickups } from './pickups.js';
import { createPlayer } from './player.js';
import { resetRunlog, logSample } from './runlog.js';
import { showResults } from './results.js';
import { createView, followCamera, prewarm, snapCamera } from './scene.js';
import { anyOpen, armBack, closeAll, closeScreen, initScreens, isOpen, onStackChange, registerScreen } from './screens.js';
import { initSettingsUi } from './settingsui.js';
import { DEBUG, qualityPreset } from './settings.js';
import { hideTitle, initTitle, showTitle } from './title.js';
import { transit } from './transition/index.js';
import { initTutorial } from './tutorial.js';
import { resetState, S, U } from './state.js';
import { createWaves } from './waves.js';
import { applyWater } from './water.js';
import { hideGroundCover } from './cover.js';
import { createArsenal } from './weapons/index.js';

if (isTouch) document.body.classList.add('touch');
if (!hasWebGL()) { bootFail('webgl'); throw new Error('WebGL2 unavailable'); }

const canvas = $('c');
const view = createView(canvas, $('viewport'), !isTouch);
const quality = qualityPreset(isTouch);
initInput(canvas, $('joy'), $('knob'), $('jump'));
initDmgNums($('dmgs'));

let A;
try {
  A = await loadAssets(bootProgress);
} catch (err) {
  bootFail('load');
  throw err;
}
const map = A.mapData, groundAt = map.groundAt;
view.scene.add(A.map.scene);
const tickWater = applyWater(A.map.scene);
if (!quality.cover) hideGroundCover(A.map.scene);

initFx(view.scene, view.camera, groundAt, quality.fx, A.effects);
initFireworkBurst();
view.post = createPost(view.renderer, view.scene, view.camera, quality.bloom, view.antialias ? 4 : 0);
fx.post = view.post;
view.resize();

const model = (name, fallback) => A.pickups.scene.getObjectByName(name) ?? A.pickups.scene.getObjectByName(fallback);
const w = {
  map,
  player: createPlayer(A.skeleton, view.scene),
  enemies: createEnemies(A.vats, view.scene, map),
  shots: createShots(view.scene, model('dullahan_head', 'guard_skull')),
  boss: createBoss(A.king, view.scene),
  pickups: createPickups(view.scene, A.pickups.scene),
};
w.enemies.cap = isTouch ? 400 : 1000;
w.weapons = createArsenal({ scene: view.scene, model, enemies: w.enemies, boss: w.boss, map, S, U });
const flow = createFlow(w, won => endRun(won ? 'win' : 'lose'));
w.chests = createChests(view.scene, model('chest'), map, c => flow.openChest(c));
w.events = createEvents(view.scene, map, w.enemies, {
  heal: amount => flow.heal(amount),
  bless: s => flow.openChest({ x: s.x, y: s.y, z: s.z }),
  challengeDone: s => { sfx('challenge_done'); w.chests.drop(s.x + 1.5, s.z); w.chests.drop(s.x - 1.5, s.z); },
});
w.waves = createWaves(w.enemies);
input.onJump = () => w.player.jump(S, U);
const minimap = createMinimap($('mm'), $('mmName'), map);
const ambient = createAmbient(view, quality.ambient);
const autoQuality = createAutoQuality(view, isTouch);
initSettingsUi(autoQuality);
initMetaUi();
initTutorial();
const debug = DEBUG
  ? await (await import('./debug/index.js')).initDebug({ S, U, w, view, flow, step: (n, ms = 16) => { for (let i = 0; i < n; i++) frame(last + ms); } })
  : null;

// phase: 'title' (menu over a frozen world), 'play', 'over' (results)
let phase = 'title';
const isPlaying = () => phase === 'play' && !S.dead;

for (const id of ['altar', 'codex']) registerScreen(id, { transition: 'crystals' });
for (const id of ['settings', 'credits']) registerScreen(id);
for (const id of ['levelup', 'chest', 'over']) registerScreen(id, { closable: false });
initScreens();
const countdown = createCountdown($('countdown'), () => { S.paused = anyOpen(); });
let stackWasPause = false;
onStackChange(stack => {
  const leftPause = stackWasPause && !stack.includes('pause');
  stackWasPause = stack.includes('pause');
  if (phase !== 'play') return;
  S.paused = stack.length > 0;
  if (stack.length > 0) countdown.cancel();
  else if (leftPause) { S.paused = true; countdown.start(); }
});
initPause({ isPlaying, onAbandon: () => { closeAll(); endRun('abandon'); } });
initTitle(() => transit('iris', startRun));
addEventListener('langchange', () => { refreshHudText(S); renderInventory(S); });

function reset() {
  countdown.cancel();
  autoQuality.restart();
  resetState();
  applyMeta(S, U);
  resetRunlog(); resetCombat(); resetTime(); resetShake(); clearFx(); clearDmgNums();
  for (const k of ['enemies', 'pickups', 'weapons', 'boss', 'shots', 'chests', 'events', 'waves']) w[k].clear();
  hideBossBar();
  input.camYaw = 0;
  snapCamera(S);
  renderInventory(S);
  flow.discoverWeapons();
  updateHud(S);
}

function endRun(outcome) {
  phase = 'over';
  countdown.cancel();
  S.paused = true;
  S.ended = true;
  // Endless continues the same run, so only pay what this run has earned since the last results screen.
  const souls = soulsFor(S) - S.soulsPaid;
  S.soulsPaid += souls;
  bankSouls(souls);
  refreshSouls();
  transit('shatter', () => showResults(S, outcome, souls), { tone: outcome });
}

function trackRegion() {
  const region = map.regionAt(S.x, S.z);
  const id = region?.id ?? null;
  if (id === S.region) return;
  S.region = id;
  if (region) { showBanner(t(`region.${region.id}`)); sfx('region'); }
}

function update(dt) {
  S.t += dt;
  trackRegion();
  w.player.move(dt, S, U, readMove(dt), input.camYaw, map);
  w.enemies.spawnTick(dt, S);
  w.waves.update(S);
  w.enemies.update(dt, S, flow.enemyHurt, w.shots);
  w.shots.update(dt, S, groundAt, flow.enemyHurt);
  const thrown = w.weapons.update(dt, groundAt);
  if (thrown !== null) {
    w.player.playOverlay('Throw', Math.min(0.4, 0.9 / U.rate));
    w.player.aim(S, thrown, Math.min(0.3, 0.45 / U.rate));
  }
  w.enemies.reap(flow.onEnemyDeath, flow.onRevive);
  w.pickups.update(dt, S, U, groundAt);
  w.chests.update(dt, S);
  w.events.update(dt, S);
  flow.update(dt);
  logSample(dt, S);
  tickCombat(dt);
}

function sync(gameDt, realDt) {
  const animDt = S.paused ? 0 : gameDt, time = worldTime;
  w.player.sync(animDt, S, time * 1000, groundAt);
  w.boss.sync(animDt, S);
  w.shots.sync(time);
  w.pickups.sync(time);
  w.chests.sync(time);
  w.events.sync(time);
  w.weapons.sync(animDt, time);
  tickWater(time);
  followCamera(view.camera, S, input.camYaw, input.zoom, realDt, groundAt);
  // After the camera: off-screen enemies are culled against this frame's view.
  w.enemies.sync(S.t, S, view.camera);
}

let last = performance.now();
let direct = () => {};
// Drives idle motion (water, bobbing, effects) and stops with the game; the chest screen keeps its fireworks.
let worldTime = 0;
const worldFrozen = () => isOpen('levelup') || isOpen('pause');

function loop(now) {
  requestAnimationFrame(loop);
  frame(now);
}

function frame(now) {
  const realDt = Math.max(0, Math.min(0.05, (now - last) / 1000));
  last = now;
  const t0 = performance.now();
  const T = tickTime(realDt);
  resetFrameBudgets(); resetDmgBudget();
  countdown.tick(realDt);
  autoQuality.update(realDt, phase === 'play' && !S.paused);
  if (!S.paused) { update(T.game); updateHud(S); }
  if (!S.dead && !S.paused && !anyOpen()) flow.checkLevel(realDt);
  updateCombo(S, S.paused ? 0 : realDt);
  tickBanner(realDt);
  const frozen = worldFrozen();
  if (!frozen) worldTime += realDt;
  sync(T.game, realDt);
  ambient.update(realDt, S);
  updateFx(frozen ? 0 : T.fx, view.camera, view.height);
  view.post.update(realDt, now * 0.001);
  view.post.render();
  updateDmgNums(S.paused ? 0 : realDt, view.camera, view.cssW, view.cssH);
  updateChestArrows(w.chests.list, view.camera, view.cssW, view.cssH);
  minimap.update(realDt, S, w);
  direct(realDt, phase, S, w.boss, input.camYaw);
  debug?.stats(realDt, performance.now() - t0);
}

function begin() {
  phase = 'play';
  S.paused = anyOpen();
  last = performance.now();
  armBack();
}

function toTitle() {
  closeAll();
  reset();
  phase = 'title';
  showTitle();
}

function startRun() {
  closeAll();
  hideTitle();
  reset();
  begin();
}

function continueEndless() {
  closeScreen('over', true);
  S.endless = true;
  S.ended = false;
  begin();
}

$('retryBtn').onclick = () => transit('slash', startRun);
$('continueBtn').onclick = () => transit('slash', continueEndless);
$('menuBtn').onclick = () => transit('jaws', toTitle);
$('overAltarBtn').onclick = () => transit('crystals', () => { toTitle(); openAltar(); });

toTitle();
warmFx(view.renderer);
await prewarm(view);
requestAnimationFrame(loop);
bootDone();
direct = initAudio();
