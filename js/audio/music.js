import { load } from './bank.js';
import { audio } from './engine.js';
import { createLoop } from './loop.js';

const MUFFLED_HZ = 700, MUFFLED_GAIN = 0.55, MUFFLED_AMBIENCE = 0.4;
const loop = createLoop('musicLoop');
let jingle = null, jingleId = 0, muffled = false;

function stopJingle() {
  jingleId++;
  jingle?.stop();
  jingle = null;
}

export function setMusic(theme, fade) {
  if (theme) stopJingle();
  loop(theme && `music_${theme}`, fade);
}

export async function playJingle(name) {
  stopJingle();
  if (!audio) return;
  const id = jingleId;
  const buffer = await load(audio.ctx, `jingle_${name}`);
  if (!buffer || id !== jingleId) return;
  jingle = audio.ctx.createBufferSource();
  jingle.buffer = buffer;
  jingle.connect(audio.music);
  jingle.start();
}

// Menus over the run (pause, level-up, chest) push the music and atmosphere into the background.
export function setMuffled(on) {
  if (!audio || on === muffled) return;
  muffled = on;
  const { ctx, muffle, duck, ambience } = audio, now = ctx.currentTime;
  muffle.frequency.setTargetAtTime(on ? MUFFLED_HZ : ctx.sampleRate / 2, now, 0.08);
  duck.gain.setTargetAtTime(on ? MUFFLED_GAIN : 1, now, 0.08);
  ambience.gain.setTargetAtTime(on ? MUFFLED_AMBIENCE : 1, now, 0.08);
}
