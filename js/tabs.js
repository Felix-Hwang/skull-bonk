// Tab bar inside a screen: buttons with data-tab switch the panel with the matching data-panel.
export function selectTab(root, name) {
  root.querySelectorAll('[data-tab]').forEach(b => {
    b.classList.toggle('on', b.dataset.tab === name);
    b.setAttribute('aria-selected', b.dataset.tab === name);
  });
  root.querySelectorAll('[data-panel]').forEach(p => p.classList.toggle('hidden', p.dataset.panel !== name));
  const body = root.querySelector('.body');
  if (body) body.scrollTop = 0;
}

export function initTabs(root, first) {
  root.querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => selectTab(root, b.dataset.tab); });
  selectTab(root, first);
}
