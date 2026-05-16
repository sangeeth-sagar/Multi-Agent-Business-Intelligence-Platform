<template>
  <div class="stats-bar">
    <div class="stat-card glass-panel">
      <span class="stat-label mono">Compute Latency</span>
      <span class="stat-value" style="color:var(--on-surface)">{{ latency }}</span>
    </div>
    <div class="stat-card glass-panel">
      <span class="stat-label mono">Log Entries</span>
      <span class="stat-value" style="color:var(--secondary)">{{ logCount }}</span>
    </div>
    <div class="stat-card glass-panel" style="border-bottom: 2px solid var(--primary)">
      <span class="stat-label mono">Job ID</span>
      <span class="stat-value mono" style="color:var(--primary);font-size:13px">
        {{ shortJobId }}
      </span>
    </div>
    <div class="stat-card glass-panel">
      <span class="stat-label mono">Status</span>
      <span class="stat-value mono" :class="`sv--${status}`" style="font-size:13px">
        {{ status.toUpperCase() }}
      </span>
    </div>
    <div class="stat-card glass-panel">
      <span class="stat-label mono">Est. Cost</span>
      <span class="stat-value" style="color:var(--tertiary)">{{ estCost }}</span>
    </div>
    <div class="stat-card glass-panel">
      <span class="stat-label mono">QA Score</span>
      <span class="stat-value" style="color:var(--success)">{{ qaScore }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status:    { type: String, default: 'idle' },
  jobId:     { type: String, default: null },
  logCount:  { type: Number, default: 0 },
  startedAt: { type: Number, default: 0 },
  endedAt:   { type: Number, default: 0 },
  result:    { type: Object, default: null },
})

const latency    = computed(() => {
  if (!props.startedAt || !props.endedAt) return '---'
  return `${((props.endedAt - props.startedAt) / 1000).toFixed(1)}s`
})
const shortJobId = computed(() => props.jobId ? `#${props.jobId.slice(0,8).toUpperCase()}` : '#---')

const estCost = computed(() => {
  const sj = props.result?.structured_json
  if (!sj) return '---'
  const tokens = (sj.total_tokens || 0)
  if (!tokens) return '---'
  return `$${((tokens / 1000) * 0.002).toFixed(4)}`
})

const qaScore = computed(() => {
  if (!props.result?.structured_json?.qa_score) return '---'
  return `${(props.result.structured_json.qa_score * 100).toFixed(0)}%`
})
</script>

<style scoped>
.stats-bar {
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px;
  flex-shrink: 0;
}
.stat-card {
  padding: 14px; border-radius: 4px;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px;
  text-align: center;
}
.stat-label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.07em; color: var(--outline); }
.stat-value { font-size: 20px; font-weight: 600; letter-spacing: -0.02em; line-height: 1; }

.sv--idle       { color: var(--outline); }
.sv--connecting { color: var(--tertiary); }
.sv--processing { color: var(--primary); }
.sv--completed  { color: var(--secondary); }
.sv--failed     { color: var(--error); }
</style>