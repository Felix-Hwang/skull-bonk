import { load } from './bank.js';
import { audio } from './engine.js';
import { LOOP_PAD, LOOPS } from './loops.js';

function startVoice(buffer, name, to, fade) {
  const { ctx } = audio;
  const source = ctx.createBufferSource(), gain = ctx.createGain();
  source.buffer = buffer;
  source.loop = true;
  source.loopStart = LOOP_PAD;
  source.loopEnd = LOOP_PAD + LOOPS[name];
  gain.gain.setValueAtTime(0, ctx.currentTime);
  gain.gain.linearRampToValueAtTime(1, ctx.currentTime + fade);
  source.connect(gain).connect(to);
  source.start(0, LOOP_PAD);
  return { source, gain };
}

function fadeOut({ source, gain }, seconds) {
  const now = audio.ctx.currentTime;
  gain.gain.cancelScheduledValues(now);
  gain.gain.setValueAtTime(gain.gain.value, now);
  gain.gain.linearRampToValueAtTime(0, now + seconds);
  source.stop(now + seconds + 0.05);
}

// One loop at a time on a bus, crossfading on change. Safe to call every frame with the wanted loop.
export function createLoop(bus) {
  let wanted = null, voice = null;
  return async (name, fade = 1) => {
    if (!audio || name === wanted) return;
    wanted = name;
    if (voice) fadeOut(voice, fade);
    voice = null;
    if (!name) return;
    const buffer = await load(audio.ctx, name);
    if (buffer && wanted === name && !voice) voice = startVoice(buffer, name, audio[bus], fade);
  };
}
