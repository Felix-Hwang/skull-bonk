import { load, prefetch } from './bank.js';
import { createDirector } from './director.js';
import { initEngine } from './engine.js';
import { SOUNDS } from './table.js';
import { initUiSounds } from './ui.js';

// Call after boot so audio downloads never delay the loading screen. Returns the per-frame director.
export function initAudio() {
  const names = Object.keys(SOUNDS);
  prefetch(names);
  initEngine(ctx => names.forEach(name => load(ctx, name)));
  initUiSounds();
  return createDirector();
}
