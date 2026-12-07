const POOL = 160, GRAVITY = 90, DRAG = 1.4;
const SQUARE = 0, SPARKLE = 1;

// Fixed-size pool of pixel confetti and sparkles drawn on a low-resolution canvas.
export function createConfetti(canvas) {
  const ctx = canvas.getContext('2d');
  const px = new Float32Array(POOL), py = new Float32Array(POOL), vx = new Float32Array(POOL), vy = new Float32Array(POOL);
  const life = new Float32Array(POOL), maxLife = new Float32Array(POOL), size = new Float32Array(POOL);
  const kind = new Uint8Array(POOL), color = new Array(POOL).fill('#fff');
  let count = 0;

  const pick = colors => colors[Math.floor(Math.random() * colors.length)];

  function add(type, x, y, dx, dy, ttl, s, colors) {
    if (count >= POOL) return;
    const k = count++;
    px[k] = x; py[k] = y; vx[k] = dx; vy[k] = dy;
    life[k] = maxLife[k] = ttl; size[k] = s; kind[k] = type; color[k] = pick(colors);
  }

  function remove(k) {
    const last = --count;
    px[k] = px[last]; py[k] = py[last]; vx[k] = vx[last]; vy[k] = vy[last];
    life[k] = life[last]; maxLife[k] = maxLife[last]; size[k] = size[last]; kind[k] = kind[last]; color[k] = color[last];
  }

  function draw(k) {
    const x = Math.round(px[k]), y = Math.round(py[k]), s = size[k];
    ctx.fillStyle = color[k];
    if (kind[k] === SQUARE) { ctx.fillRect(x, y, s, s); return; }
    const arm = Math.max(1, Math.round(s * Math.sin(Math.PI * life[k] / maxLife[k])));
    ctx.fillRect(x - arm, y, arm * 2 + 1, 1);
    ctx.fillRect(x, y - arm, 1, arm * 2 + 1);
  }

  return {
    resize(w, h) { canvas.width = w; canvas.height = h; },
    burst(cx, cy, n, colors) {
      for (let i = 0; i < n; i++) add(SQUARE, cx, cy, (Math.random() - 0.5) * 180, -50 - Math.random() * 90, 1.6 + Math.random(), 1 + Math.floor(Math.random() * 2), colors);
    },
    rain(n, colors) {
      for (let i = 0; i < n; i++) add(SQUARE, Math.random() * canvas.width, -2, (Math.random() - 0.5) * 30, 15 + Math.random() * 30, 3 + Math.random(), 1 + Math.floor(Math.random() * 2), colors);
    },
    sparkle(cx, cy, radius, colors) {
      const a = Math.random() * 6.283, d = radius * (0.4 + Math.random() * 0.6);
      add(SPARKLE, cx + Math.cos(a) * d, cy + Math.sin(a) * d, 0, -4, 0.5 + Math.random() * 0.4, 2 + Math.floor(Math.random() * 3), colors);
    },
    step(dt) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let k = 0; k < count; k++) {
        if ((life[k] -= dt) <= 0 || py[k] > canvas.height + 4) { remove(k); k--; continue; }
        if (kind[k] === SQUARE) { vy[k] += GRAVITY * dt; vx[k] *= Math.max(0, 1 - DRAG * dt); }
        px[k] += vx[k] * dt; py[k] += vy[k] * dt;
        draw(k);
      }
    },
    clear() { count = 0; ctx.clearRect(0, 0, canvas.width, canvas.height); },
  };
}
