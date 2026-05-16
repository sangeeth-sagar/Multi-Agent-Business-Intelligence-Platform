<template>
  <header class="navbar">
    <div class="navbar-left">
      <span class="navbar-logo">AIGen_Flow</span>
      <span class="navbar-ver mono">WORKFLOW_V1</span>
    </div>
    <div class="navbar-right">
      <div class="status-chip" :class="statusClass">
        <span class="material-symbols-outlined" style="font-size:14px">sensors</span>
        <span class="mono">{{ statusLabel }}</span>
      </div>
      <button class="nav-btn mono">
        <span class="material-symbols-outlined" style="font-size:16px">account_circle</span>
        ADMIN_CORE
      </button>
      <button class="nav-btn mono">
        <span class="material-symbols-outlined" style="font-size:16px">settings</span>
        PREFERENCES
      </button>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  healthy: { type: Boolean, default: null }
})

const statusClass = computed(() => {
  if (props.healthy === null) return 'status-checking'
  return props.healthy ? 'status-online' : 'status-offline'
})

const statusLabel = computed(() => {
  if (props.healthy === null) return 'NODE_CHECKING...'
  return props.healthy ? 'NODE_STATUS: ONLINE' : 'NODE_STATUS: OFFLINE'
})
</script>

<style scoped>
.navbar {
  position: fixed; top: 0; left: 0; right: 0; height: 56px; z-index: 100;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 48px;
  background: var(--background);
  border-bottom: 1px solid var(--outline-variant);
}
.navbar-left  { display: flex; align-items: center; gap: 16px; }
.navbar-right { display: flex; align-items: center; gap: 20px; }

.navbar-logo {
  font-size: 18px; font-weight: 700; letter-spacing: -0.03em;
  color: var(--primary); line-height: 1;
}
.navbar-ver {
  font-size: 10px; color: var(--outline); letter-spacing: 0.08em;
  border: 1px solid var(--outline-variant); padding: 2px 8px; border-radius: 2px;
}

.status-chip {
  display: flex; align-items: center; gap: 6px;
  font-size: 11px; letter-spacing: 0.05em; padding: 4px 10px;
  border-radius: 2px; border: 1px solid;
  transition: all 0.3s;
}
.status-online   { color: var(--secondary); border-color: rgba(78,222,163,0.3); background: rgba(78,222,163,0.06); animation: pulse-glow 3s ease-in-out infinite; }
.status-offline  { color: var(--error);     border-color: rgba(255,180,171,0.3); background: rgba(255,180,171,0.06); }
.status-checking { color: var(--outline);   border-color: var(--outline-variant); }

.nav-btn {
  display: flex; align-items: center; gap: 6px;
  background: none; border: none; cursor: pointer;
  color: var(--on-surface-variant); font-size: 11px; letter-spacing: 0.04em;
  transition: color 0.2s; font-family: 'JetBrains Mono', monospace;
}
.nav-btn:hover { color: var(--primary); }

@media (max-width: 768px) {
  .navbar { padding: 0 16px; }
  .navbar-right .nav-btn { display: none; }
}
</style>
