import * as THREE from 'three';

// Procedural canvas textures for effects, built once on first use.
const cache = {};

function canvasTexture(size, draw) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function radial(g, s, stops) {
  const grad = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  for (const [t, c] of stops) grad.addColorStop(t, c);
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
}

const BUILDERS = {
  ring: () => canvasTexture(128, (g, s) => radial(g, s, [
    [0, 'rgba(255,255,255,0)'], [0.72, 'rgba(255,255,255,0)'], [0.86, 'rgba(255,255,255,1)'], [1, 'rgba(255,255,255,0)'],
  ])),
  disc: () => canvasTexture(128, (g, s) => radial(g, s, [
    [0, 'rgba(255,255,255,0.35)'], [0.8, 'rgba(255,255,255,0.55)'], [0.92, 'rgba(255,255,255,1)'], [1, 'rgba(255,255,255,0)'],
  ])),
  beam: () => canvasTexture(64, (g, s) => {
    const grad = g.createLinearGradient(0, s, 0, 0);
    grad.addColorStop(0, 'rgba(255,255,255,1)');
    grad.addColorStop(0.3, 'rgba(255,255,255,0.7)');
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, s, s);
  }),
  scorch: () => canvasTexture(128, (g, s) => {
    radial(g, s, [[0, 'rgba(255,255,255,0.9)'], [0.55, 'rgba(255,255,255,0.6)'], [1, 'rgba(255,255,255,0)']]);
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(255,255,255,${Math.random() * 0.4})`;
      const a = Math.random() * 6.283, r = Math.random() * s * 0.45;
      g.beginPath();
      g.arc(s / 2 + Math.cos(a) * r, s / 2 + Math.sin(a) * r, 2 + Math.random() * 6, 0, 6.283);
      g.fill();
    }
  }),
  crack: () => canvasTexture(128, (g, s) => {
    g.strokeStyle = 'rgba(255,255,255,1)';
    g.lineCap = 'round';
    for (let i = 0; i < 9; i++) {
      let x = s / 2, y = s / 2, a = i / 9 * 6.283 + Math.random() * 0.4;
      g.lineWidth = 4;
      g.beginPath();
      g.moveTo(x, y);
      for (let j = 0; j < 5; j++) {
        a += (Math.random() - 0.5) * 0.9;
        x += Math.cos(a) * s * 0.09; y += Math.sin(a) * s * 0.09;
        g.lineTo(x, y);
        g.lineWidth = Math.max(1, 4 - j);
      }
      g.stroke();
    }
  }),
  rune: () => canvasTexture(256, (g, s) => {
    g.strokeStyle = 'rgba(255,255,255,1)';
    g.lineWidth = 6;
    g.beginPath(); g.arc(s / 2, s / 2, s * 0.46, 0, 6.283); g.stroke();
    g.lineWidth = 3;
    g.beginPath(); g.arc(s / 2, s / 2, s * 0.38, 0, 6.283); g.stroke();
    g.beginPath();
    for (let i = 0; i <= 5; i++) {
      const a = i * 6.283 * 2 / 5 - Math.PI / 2;
      const px = s / 2 + Math.cos(a) * s * 0.38, py = s / 2 + Math.sin(a) * s * 0.38;
      if (i === 0) g.moveTo(px, py); else g.lineTo(px, py);
    }
    g.stroke();
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * 6.283;
      g.save();
      g.translate(s / 2 + Math.cos(a) * s * 0.42, s / 2 + Math.sin(a) * s * 0.42);
      g.rotate(a);
      g.fillStyle = 'white';
      g.fillRect(-3, -6, 6, 12);
      g.restore();
    }
  }),
};

export function fxTexture(name) {
  return cache[name] ??= BUILDERS[name]();
}
