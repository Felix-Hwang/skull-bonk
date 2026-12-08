import { onStackChange } from '../screens.js';
import { sfx } from './sfx.js';

// First matching selector wins; null keeps the button silent.
const BUTTONS = [
  ['#jump', null],
  ['.x, #confirmNo', 'ui_close'],
  ['[data-tab]', 'ui_tab'],
  ['#playBtn, #prepareGo, #retryBtn, #continueBtn', 'ui_start'],
  ['#cards.banish .card', 'ui_banish'],
  ['#cards .card, #chestBtn', 'ui_select'],
  ['#rerollBtn', 'ui_reroll'],
  ['.card.alt.can', 'ui_buy'],
  ['.card.alt.locked', 'ui_deny'],
  ['button', 'ui_click'],
];

function onClick(e) {
  const button = e.target.closest?.('button');
  if (!button) return;
  const name = BUTTONS.find(([selector]) => button.matches(selector))?.[1];
  if (name) sfx(name);
}

// Capture phase: the class that tells the sounds apart is read before the button's handler redraws it.
export function initUiSounds() {
  document.addEventListener('click', onClick, true);
  let paused = false;
  onStackChange(stack => {
    const now = stack.includes('pause');
    if (now && !paused) sfx('pause');
    paused = now;
  });
}
