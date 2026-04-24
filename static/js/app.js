// ── MODAL HELPERS ──
function openModal(id) {
  document.getElementById(id).classList.add('open');
}
function closeModal(id) {
  document.getElementById(id).classList.remove('open');
}

// Create workspace
['openCreateWs', 'openCreateWs2', 'openCreateWs3'].forEach(id => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('click', () => openModal('createWsModal'));
});
document.getElementById('closeCreateWs')?.addEventListener('click', () => closeModal('createWsModal'));
document.getElementById('createWsModal')?.addEventListener('click', e => {
  if (e.target === e.currentTarget) closeModal('createWsModal');
});
