export function hideGroundCover(root) {
  root.traverse(o => { if (o.name.startsWith('Cover_')) { o.visible = false; o.userData.skipWarmup = true; } });
}
