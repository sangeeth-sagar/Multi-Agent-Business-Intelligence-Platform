<template>
  <Teleport to="body">
    <div class="modal-overlay" @click.self="$emit('close')">
      <div class="modal glass-panel">
        <div class="modal-header">
          <span class="material-symbols-outlined" style="color:var(--primary)">dns</span>
          <h3 class="mono modal-title">SYSTEM_HEALTH</h3>
          <button class="close-btn" @click="$emit('close')">✕</button>
        </div>

        <div v-if="loading" class="mono loading">CHECKING...</div>

        <div v-else-if="health" class="health-grid">
          <div v-for="(val, key) in displayRows" :key="key" class="health-row">
            <span class="mono h-key">{{ key }}</span>
            <span class="mono h-val" :class="valClass(val)">{{ val }}</span>
          </div>
        </div>

        <button class="refresh-btn mono" @click="load">↻ REFRESH</button>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useSystemHealth } from '../composables/useSystemHealth'

defineEmits(['close'])

const { health, loading, fetchHealth } = useSystemHealth()

const displayRows = computed(() => ({
  'API':             health.value?.api ?? '---',
  'DATABASE':        health.value?.database ?? '---',
  'REDIS':           health.value?.redis ?? '---',
  'CELERY_WORKERS':  String(health.value?.celery_workers ?? '---'),
  'TOTAL_JOBS':      String(health.value?.total_jobs ?? '---'),
  'COMPLETED_JOBS':  String(health.value?.completed_jobs ?? '---'),
}))

function valClass(val) {
  if (val === 'healthy') return 'v--ok'
  if (val === 'unhealthy' || val === 'unreachable') return 'v--err'
  return 'v--neutral'
}

async function load() { await fetchHealth() }
onMounted(load)
</script>

<style scoped>
.modal-overlay{ position:fixed;inset:0;background:rgba(0,0,0,0.6);z-index:1000;display:flex;align-items:center;justify-content:center; }
.modal        { min-width:340px;padding:24px;border-radius:8px;display:flex;flex-direction:column;gap:16px; }
.modal-header { display:flex;align-items:center;gap:10px; }
.modal-title  { font-size:13px;letter-spacing:0.08em;color:var(--primary);flex:1; }
.close-btn    { background:none;border:none;color:var(--on-surface-variant);cursor:pointer;font-size:16px;padding:2px 6px; }
.close-btn:hover{ color:var(--on-surface); }
.loading      { font-size:11px;color:var(--on-surface-variant);text-align:center;padding:20px 0; }
.health-grid  { display:flex;flex-direction:column;gap:8px; }
.health-row   { display:flex;justify-content:space-between;align-items:center;padding:8px 12px;background:var(--surface-container-lowest);border-radius:4px; }
.h-key        { font-size:11px;color:var(--on-surface-variant);letter-spacing:0.05em; }
.h-val        { font-size:12px;font-weight:500; }
.v--ok        { color:var(--secondary); }
.v--err       { color:var(--error); }
.v--neutral   { color:var(--on-surface); }
.refresh-btn  { font-size:10px;padding:6px 14px;background:none;border:1px solid var(--outline-variant);color:var(--on-surface-variant);border-radius:2px;cursor:pointer;align-self:flex-end;transition:all 0.2s; }
.refresh-btn:hover{ border-color:var(--outline);color:var(--on-surface); }
</style>