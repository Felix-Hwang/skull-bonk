import { buffer } from './bank.js';
import { audio } from './engine.js';
import { SOUNDS } from './table.js';

const MAX_VOICES = 28, NEAR = 7, FAR = 34, PAN_SPAN = 18, STREAK = 0.6;
const GEM_STEPS = [0, 2, 3, 5, 7, 8, 10, 12];
const listener = { x: 0, z: 0, yaw: 0 };
const lastAt = new Map(), live = new Map();
let total = 0;

export function setListener(x, z, yaw) {
  listener.x = x; listener.z = z; listener.yaw = yaw;
}

// Fades with distance from the player and pans by the side of the camera the source is on.
function place(x, z) {
  const dx = x - listener.x, dz = z - listener.z;
  const side = dx * Math.cos(listener.yaw) - dz * Math.sin(listener.yaw);
  return {
    volume: Math.min(1, 1 - (Math.hypot(dx, dz) - NEAR) / (FAR - NEAR)),
    pan: Math.max(-0.8, Math.min(0.8, side / PAN_SPAN)),
  };
}

function start(name, rate, volume, pan) {
  const { ctx } = audio;
  const source = ctx.createBufferSource(), gain = ctx.createGain();
  source.buffer = buffer(name);
  source.playbackRate.value = rate;
  gain.gain.value = volume;
  let tail = source.connect(gain);
  if (pan && ctx.createStereoPanner) {
    const panner = ctx.createStereoPanner();
    panner.pan.value = pan;
    tail = tail.connect(panner);
  }
  tail.connect(audio.sfx);
  live.set(name, (live.get(name) ?? 0) + 1);
  total++;
  source.onended = () => { live.set(name, live.get(name) - 1); total--; };
  source.start();
}

// Cheap to call from hot loops: a sound that is too soon or too crowded is simply skipped.
export function sfx(name, { x, z, rate = 1, gain = 1 } = {}) {
  if (audio?.ctx.state !== 'running' || !buffer(name)) return;
  const rules = SOUNDS[name], now = audio.ctx.currentTime;
  if (now - (lastAt.get(name) ?? -9) < rules.gap) return;
  if ((live.get(name) ?? 0) >= rules.voices || (total >= MAX_VOICES && !rules.keep)) return;
  let pan = 0;
  if (x !== undefined) {
    const at = place(x, z);
    if (at.volume <= 0) return;
    gain *= at.volume;
    pan = at.pan;
  }
  lastAt.set(name, now);
  start(name, rate * (1 + (Math.random() - 0.5) * rules.jitter), gain, pan);
}

let gemStep = 0, gemAt = -9;

// Gems picked up in a row climb a scale.
export function gemSfx() {
  const now = performance.now() / 1000;
  if (now - gemAt < SOUNDS.gem.gap) return;
  if (now - gemAt > STREAK) gemStep = 0;
  gemAt = now;
  sfx('gem', { rate: 2 ** (GEM_STEPS[gemStep++ % GEM_STEPS.length] / 12) });
}
