export const isTouch = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window;

export const input = { keys: {}, camYaw: 0, zoom: 18, joyId: null, joyX: 0, joyY: 0, dragId: null, dragX: 0, onJump: () => {} };

const DOUBLE_TAP_MS = 300;

// The game owns every touch gesture, so block pinch, two-finger drags and double-tap zoom explicitly.
function blockZoom() {
  const stop = e => e.preventDefault();
  for (const type of ['gesturestart', 'gesturechange', 'gestureend']) document.addEventListener(type, stop, { passive: false });
  document.addEventListener('touchmove', e => { if (e.touches.length > 1 || (e.scale && e.scale !== 1)) e.preventDefault(); }, { passive: false });
  document.addEventListener('dblclick', stop, { passive: false });
  let lastEnd = 0;
  document.addEventListener('touchend', e => {
    const now = performance.now();
    if (now - lastEnd < DOUBLE_TAP_MS && !e.target.closest('button, input, textarea, a')) e.preventDefault();
    lastEnd = now;
  }, { passive: false });
}

export function initInput(canvas, joyEl, knob, jumpBtn) {
  blockZoom();
  addEventListener('keydown', e => {
    input.keys[e.code] = true;
    if (e.code === 'Space') { if (!e.repeat) input.onJump(); e.preventDefault(); }
  });
  addEventListener('keyup', e => { input.keys[e.code] = false; });
  // The keyup never arrives when focus leaves mid-press (alt-tab), which would leave the skeleton walking.
  addEventListener('blur', () => { input.keys = {}; });

  canvas.addEventListener('pointerdown', e => {
    const r = canvas.getBoundingClientRect();
    if (isTouch && e.pointerType !== 'mouse' && e.clientX < r.left + r.width * 0.5 && input.joyId === null) {
      input.joyId = e.pointerId;
      input.joyOx = e.clientX; input.joyOy = e.clientY; input.joyX = input.joyY = 0;
      joyEl.style.display = 'block';
      joyEl.style.left = e.clientX + 'px'; joyEl.style.top = e.clientY + 'px';
      knob.style.transform = '';
    } else if (input.dragId === null) {
      input.dragId = e.pointerId; input.dragX = e.clientX;
    }
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    if (e.pointerId === input.joyId) {
      let dx = e.clientX - input.joyOx, dy = e.clientY - input.joyOy;
      const d = Math.hypot(dx, dy), max = 50;
      if (d > max) { dx *= max / d; dy *= max / d; }
      input.joyX = dx / max; input.joyY = -dy / max;
      knob.style.transform = `translate(${dx}px,${dy}px)`;
    } else if (e.pointerId === input.dragId) {
      input.camYaw -= (e.clientX - input.dragX) * 0.008;
      input.dragX = e.clientX;
    }
  });
  const end = e => {
    if (e.pointerId === input.joyId) { input.joyId = null; input.joyX = input.joyY = 0; joyEl.style.display = 'none'; }
    if (e.pointerId === input.dragId) input.dragId = null;
  };
  canvas.addEventListener('pointerup', end);
  canvas.addEventListener('wheel', e => {
    input.zoom = Math.max(12, Math.min(24, input.zoom + e.deltaY * 0.01));
    e.preventDefault();
  }, { passive: false });
  canvas.addEventListener('pointercancel', end);
  jumpBtn.addEventListener('pointerdown', e => { e.preventDefault(); input.onJump(); });
}

const move = [0, 0];

// Returns the shared move vector in camera space (x right, y forward), length <= 1.
export function readMove(dt) {
  const k = input.keys;
  if (k.KeyQ) input.camYaw += dt * 2.4;
  if (k.KeyE) input.camYaw -= dt * 2.4;
  let ix = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0);
  let iy = (k.KeyW || k.ArrowUp ? 1 : 0) - (k.KeyS || k.ArrowDown ? 1 : 0);
  if (input.joyId !== null) { ix = input.joyX; iy = input.joyY; }
  const l = Math.hypot(ix, iy);
  if (l > 1) { ix /= l; iy /= l; }
  move[0] = ix; move[1] = iy;
  return move;
}
