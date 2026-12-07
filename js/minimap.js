import { getLang, t } from './i18n/index.js';
import { drawIcon } from './icons.js';

const SIZE = 120, REDRAW = 0.1;
const SHRINE_ICONS = { bless: 'star', challenge: 'sword', spring: 'heart' };
const MARKER = 14, BOSS_MARKER = 20;

function hexRgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// Shaded overview of the whole map, drawn once: region color, darker low ground, water in blue.
function renderBase(map) {
  const c = document.createElement('canvas');
  c.width = c.height = SIZE;
  const g = c.getContext('2d'), img = g.createImageData(SIZE, SIZE), { half } = map.meta;
  for (let py = 0; py < SIZE; py++) {
    for (let px = 0; px < SIZE; px++) {
      const x = (px + 0.5) / SIZE * half * 2 - half, z = (py + 0.5) / SIZE * half * 2 - half;
      const h = map.groundAt(x, z), region = map.regionAt(x, z);
      let rgb = region ? hexRgb(region.color) : [150, 146, 168];
      if (map.waterAt(x, z) !== null) rgb = [70, 150, 200];
      const shade = Math.max(0.45, Math.min(1.35, 0.85 + h * 0.035));
      const edge = Math.max(Math.abs(x), Math.abs(z)) > map.meta.playableBounds;
      const i = (py * SIZE + px) * 4;
      for (let k = 0; k < 3; k++) img.data[i + k] = Math.min(255, rgb[k] * shade * (edge ? 0.5 : 1));
      img.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  return c;
}

export function createMinimap(canvas, label, map) {
  const g = canvas.getContext('2d');
  const base = renderBase(map);
  const scale = SIZE / (map.meta.half * 2);
  const toPx = (x, z) => [(x + map.meta.half) * scale, (z + map.meta.half) * scale];
  let timer = 0, lastRegion;

  const marker = (x, z, id, size = MARKER) => drawIcon(g, id, ...toPx(x, z), size);

  return {
    update(dt, S, w) {
      if ((timer -= dt) > 0) return;
      timer = REDRAW;
      g.drawImage(base, 0, 0);
      for (const s of w.events.shrines) if (!s.used) marker(s.x, s.z, SHRINE_ICONS[s.kind]);
      for (const c of w.chests.list) marker(c.x, c.z, 'chest');
      if (w.boss.on) marker(w.boss.x, w.boss.z, 'crown', BOSS_MARKER);
      const [px, py] = toPx(S.x, S.z);
      g.save();
      g.translate(px, py); g.rotate(-S.face + Math.PI);
      g.fillStyle = '#fff'; g.strokeStyle = '#16115E'; g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(0, -5); g.lineTo(3.6, 4); g.lineTo(-3.6, 4); g.closePath(); g.stroke(); g.fill();
      g.restore();
      const id = map.regionAt(S.x, S.z)?.id ?? 'plaza';
      if (id !== lastRegion || label.dataset.lang !== getLang()) {
        label.textContent = t(`region.${id}`);
        label.dataset.lang = getLang();
        lastRegion = id;
      }
    },
  };
}
