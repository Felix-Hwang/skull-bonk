import { arrowFocus, focusInitial, trapTab } from './focus.js';
import { isTransitioning, transit } from './transition/index.js';

// Modal screen stack: one place that opens, closes and orders overlays, and maps ESC / browser back to "close the top one".
const EXIT_MS = 140;
const stack = [];
const defs = {};
const listeners = [];
let backFallback = () => false;
let backGuard = () => false;

// `transition` names the cover played when the player closes the screen.
export function registerScreen(id, { closable = true, onClose, transition } = {}) {
  const el = document.getElementById(id);
  const title = el.querySelector('h2');
  if (title) { title.id ||= id + 'Title'; el.setAttribute('aria-labelledby', title.id); }
  defs[id] = { el, closable, onClose, transition, prev: null, exit: 0 };
}

export const top = () => stack.at(-1) ?? null;
export const isOpen = id => stack.includes(id);
export const anyOpen = () => stack.length > 0;
export const onStackChange = fn => listeners.push(fn);
export const setBackFallback = fn => { backFallback = fn; };
export const setBackGuard = fn => { backGuard = fn; };

function changed() {
  document.body.classList.toggle('modal-open', stack.length > 0);
  listeners.forEach(fn => fn(stack));
}

// A history entry lets the phone's back button close a modal instead of leaving the page.
export function armBack() {
  if (!history.state?.sb) history.pushState({ sb: 1 }, '');
}

// Re-arm after every back press while a modal or a guarded run is up, so the next press is caught too.
function onPopState() {
  const target = isTransitioning() ? null : top();
  if (!isTransitioning()) back();
  const leaving = target && defs[target].closable ? target : null;
  if (stack.some(id => id !== leaving) || backGuard()) armBack();
}

export function openScreen(id) {
  const d = defs[id];
  if (isOpen(id)) return;
  d.prev = document.activeElement;
  stack.push(id);
  d.el.style.zIndex = 20 + stack.length;
  d.el.classList.toggle('stacked', stack.length > 1);
  clearTimeout(d.exit);
  d.el.classList.remove('hidden', 'closing');
  if (d.closable) armBack();
  changed();
  focusInitial(d.el);
}

function restoreFocus(prev) {
  const next = top();
  if (next) focusInitial(defs[next].el);
  else if (prev?.isConnected && prev.getClientRects().length) prev.focus();
  else document.activeElement?.blur();
}

// The stack changes at once; only the visual removal waits for the exit animation.
function hide(d, instant) {
  clearTimeout(d.exit);
  const done = () => { d.el.classList.add('hidden'); d.el.classList.remove('closing'); };
  if (instant) { done(); return; }
  d.el.classList.add('closing');
  d.exit = setTimeout(done, EXIT_MS);
}

export function closeScreen(id = top(), instant = false) {
  const i = stack.indexOf(id);
  if (i < 0) return;
  const wasTop = i === stack.length - 1;
  stack.splice(i, 1);
  hide(defs[id], instant);
  defs[id].onClose?.();
  changed();
  if (wasTop) restoreFocus(defs[id].prev);
}

export function closeAll() {
  while (stack.length) closeScreen(top(), true);
  Object.values(defs).forEach(d => hide(d, true));
}

// A close asked for by the player, with the screen's transition if it has one.
function dismiss(id) {
  const { transition } = defs[id];
  if (transition) transit(transition, () => closeScreen(id, true));
  else closeScreen(id);
}

function back() {
  const id = top();
  if (id && defs[id].closable) {
    dismiss(id);
    return true;
  }
  return id ? false : backFallback();
}

function onKeyDown(e) {
  if (e.code === 'Escape' && !e.repeat) { back(); return; }
  const id = top();
  if (!id) return;
  const scope = defs[id].el;
  if (e.code === 'Tab') trapTab(e, scope);
  else arrowFocus(e, scope);
}

export function initScreens() {
  addEventListener('keydown', onKeyDown);
  addEventListener('popstate', onPopState);
  document.querySelectorAll('[data-close]').forEach(b => { b.onclick = () => dismiss(b.closest('.modal').id); });
}
