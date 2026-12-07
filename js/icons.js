import { ATLAS, CELL, COLS, IDS, ROWS } from './iconset/atlas.js';

const debug = typeof location !== 'undefined' && location.search.includes('debug');
const cells = new Map(IDS.map((id, i) => [id, [(i % COLS) * CELL, Math.floor(i / COLS) * CELL]]));

// size: 1 = 20px, 2 = 32px, 3 = 48px, 4 = 64px.
export function icon(id, size = 1, cls = '') {
  if (debug && !cells.has(id)) console.warn('[icons] unknown icon', id);
  const [x, y] = cells.get(id) ?? [-CELL, -CELL];
  return `<svg class="i i${size}${cls ? ' ' + cls : ''}" viewBox="${x} ${y} ${CELL} ${CELL}" aria-hidden="true"><image href="${ATLAS}" width="${COLS * CELL}" height="${ROWS * CELL}"/></svg>`;
}

let atlas = null;

export function drawIcon(g, id, x, y, size) {
  atlas ??= Object.assign(new Image(), { src: ATLAS });
  const cell = cells.get(id);
  if (cell && atlas.complete) g.drawImage(atlas, cell[0], cell[1], CELL, CELL, x - size / 2, y - size / 2, size, size);
}

export function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(el => {
    el.innerHTML = icon(el.dataset.icon, +(el.dataset.size ?? 1));
  });
}
