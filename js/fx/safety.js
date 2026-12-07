import { settings } from '../settings.js';

// Photosensitivity guard: WCAG 2.3.1 allows at most three flashes a second, so brightness pulses share one limiter.
const GAP_MS = 400, SAME_FLASH_MS = 60;
let startedAt = -Infinity;

// Pulses starting together count as one flash; anything sooner than GAP_MS after that is dropped.
export function allowFlash() {
  if (settings.calm) return false;
  const now = performance.now();
  if (now - startedAt < SAME_FLASH_MS) return true;
  if (now - startedAt < GAP_MS) return false;
  startedAt = now;
  return true;
}
