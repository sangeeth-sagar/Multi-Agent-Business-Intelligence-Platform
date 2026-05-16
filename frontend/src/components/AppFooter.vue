<template>
  <footer class="app-footer">
    <div class="footer-left">
      <span class="mono footer-brand">AIGen_Flow</span>
      <span class="mono footer-copy">© 2024 NEURAL_SHELL_CORE</span>
    </div>
    <div class="footer-right">
      <a href="#" class="footer-link mono">API_DOCS</a>
      <a href="#" class="footer-link mono">SYSTEM_LOGS</a>
      <a href="#" class="footer-link mono">SUPPORT</a>
    </div>
  </footer>
</template>

<style scoped>
.app-footer {
  position: fixed; bottom: 0; left: 0; right: 0; height: 36px; z-index: 100;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 48px;
  background: var(--surface-container-lowest);
  border-top: 1px solid var(--outline-variant);
}
.footer-left, .footer-right { display: flex; align-items: center; gap: 16px; }
.footer-brand { font-size: 11px; color: var(--primary); letter-spacing: 0.04em; }
.footer-copy  { font-size: 10px; color: var(--tertiary); letter-spacing: 0.03em; }
.footer-link  {
  font-size: 10px; color: var(--on-tertiary-fixed-variant); text-decoration: none;
  letter-spacing: 0.05em; transition: color 0.2s;
}
.footer-link:hover { color: var(--secondary); }

@media (max-width: 768px) { .app-footer { padding: 0 16px; } .footer-right { display: none; } }
</style>
