import { settings } from '../settings.js';

const MASTER = 0.8, MUSIC = 0.65, SFX = 0.9;
const GESTURES = ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown'];

// Null until the first gesture: browsers refuse to start audio before one.
export let audio = null;
let onStart = () => {};

const curve = v => v ** 1.6;

function gain(ctx, to, value = 1) {
  const node = ctx.createGain();
  node.gain.value = value;
  node.connect(to);
  return node;
}

// Keeps a crowd of overlapping effects from clipping.
function limiter(ctx) {
  const node = ctx.createDynamicsCompressor();
  node.threshold.value = -8;
  node.ratio.value = 8;
  node.release.value = 0.15;
  node.connect(ctx.destination);
  return node;
}

// music: musicLoop -> muffle -> duck -> music volume; ambience and effects share the effect volume.
function build(ctx) {
  const master = gain(ctx, limiter(ctx), MASTER);
  const music = gain(ctx, master), sfx = gain(ctx, master);
  const duck = gain(ctx, music);
  const muffle = ctx.createBiquadFilter();
  muffle.type = 'lowpass';
  muffle.frequency.value = ctx.sampleRate / 2;
  muffle.connect(duck);
  return { ctx, music, sfx, duck, muffle, musicLoop: gain(ctx, muffle), ambience: gain(ctx, sfx) };
}

export function applyVolumes() {
  if (!audio) return;
  audio.music.gain.value = MUSIC * curve(settings.music);
  audio.sfx.gain.value = SFX * curve(settings.sfx);
}

function unlock() {
  if (!audio) {
    const Context = globalThis.AudioContext ?? globalThis.webkitAudioContext;
    if (!Context) return;
    audio = build(new Context());
    applyVolumes();
    onStart(audio.ctx);
  }
  if (audio.ctx.state !== 'running' && !document.hidden) audio.ctx.resume();
}

export function initEngine(started) {
  onStart = started;
  for (const type of GESTURES) addEventListener(type, unlock, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) audio?.ctx.suspend();
    else audio?.ctx.resume();
  });
}
