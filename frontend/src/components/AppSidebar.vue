<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <h2 class="mono brand-title">WORKFLOW_V1</h2>
      <p class="mono brand-sub">AI_ENGINE_ACTIVE</p>
    </div>

    <nav class="sidebar-nav">
      <a v-for="item in navItems" :key="item.id"
        class="nav-item"
        :class="{ 'nav-item--active': active === item.id }"
        @click.prevent="$emit('navigate', item.id)"
        href="#">
        <span class="material-symbols-outlined nav-icon"
          :style="active === item.id ? 'font-variation-settings: FILL 1' : ''">
          {{ item.icon }}
        </span>
        <span class="nav-label">{{ item.label }}</span>
      </a>
    </nav>

    <div class="sidebar-footer">
      <button class="generate-btn mono" @click="$emit('generate')" :disabled="generating">
        <span v-if="generating" class="spinner"></span>
        <span>{{ generating ? 'PROCESSING...' : 'GENERATE WORKFLOW' }}</span>
      </button>

      <div class="footer-links">
        <a class="footer-link mono" href="#" @click.prevent="$emit('system-health')">
          <span class="material-symbols-outlined" style="font-size:14px">dns</span>
          System Health
        </a>
        <a class="footer-link mono" href="http://localhost:8000/docs" target="_blank">
          <span class="material-symbols-outlined" style="font-size:14px">menu_book</span>
          API Docs
        </a>
      </div>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  active:     { type: String, default: 'scenarios' },
  generating: { type: Boolean, default: false },
})
defineEmits(['navigate', 'generate', 'system-health'])

const navItems = [
  { id: 'scenarios',   icon: 'schema',     label: 'Scenarios' },
  { id: 'constraints', icon: 'rule',       label: 'Constraints' },
  { id: 'history',     icon: 'history',    label: 'History' },
  { id: 'library',     icon: 'inventory_2',label: 'Library' },
]
</script>

<style scoped>
.sidebar {
  position: fixed; left: 0; top: 56px; bottom: 0; width: 240px; z-index: 50;
  display: flex; flex-direction: column;
  background: var(--surface-container-low);
  border-right: 1px solid var(--outline-variant);
  padding: 24px 0;
}

.sidebar-brand { padding: 0 20px 20px; border-bottom: 1px solid var(--outline-variant); margin-bottom: 8px; }
.brand-title { font-size: 11px; color: var(--primary); letter-spacing: 0.1em; text-transform: uppercase; }
.brand-sub   { font-size: 10px; color: var(--secondary); margin-top: 3px; letter-spacing: 0.05em; }

.sidebar-nav { flex: 1; padding: 8px 0; }

.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 20px; cursor: pointer; text-decoration: none;
  color: var(--on-surface-variant); transition: all 0.18s;
  border-left: 2px solid transparent;
  font-size: 13px; font-weight: 500;
}
.nav-item:hover { background: rgba(149,142,160,0.08); color: var(--on-surface); }
.nav-item--active {
  background: rgba(208,188,255,0.08);
  border-left-color: var(--primary);
  color: var(--primary);
  transform: translateX(2px);
}
.nav-icon  { font-size: 18px !important; }
.nav-label { font-size: 13px; }

.sidebar-footer { padding: 16px 16px 0; border-top: 1px solid var(--outline-variant); }

.generate-btn {
  width: 100%; padding: 12px; margin-bottom: 16px;
  background: var(--primary); color: var(--on-primary);
  border: none; cursor: pointer; font-size: 11px; letter-spacing: 0.07em;
  font-weight: 600; border-radius: 2px;
  display: flex; align-items: center; justify-content: center; gap: 8px;
  transition: box-shadow 0.2s, opacity 0.2s;
}
.generate-btn:not(:disabled):hover { box-shadow: 0 0 20px rgba(208,188,255,0.35); }
.generate-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.spinner {
  width: 12px; height: 12px;
  border: 2px solid rgba(60,0,145,0.3); border-top-color: var(--on-primary);
  border-radius: 50%; animation: spin 0.8s linear infinite;
}

.footer-links { display: flex; flex-direction: column; gap: 8px; }
.footer-link {
  display: flex; align-items: center; gap: 8px;
  font-size: 10px; color: var(--on-tertiary-fixed-variant);
  text-decoration: none; letter-spacing: 0.03em;
  transition: color 0.2s;
}
.footer-link:hover { color: var(--secondary); }

@media (max-width: 768px) { .sidebar { display: none; } }
</style>
