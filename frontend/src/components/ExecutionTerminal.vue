<template>
  <div class="terminal" :class="`terminal--${status}`">
    <!-- Terminal header -->
    <div class="term-header">
      <div class="term-header-left">
        <div class="traffic-lights">
          <div class="tl tl--red"></div>
          <div class="tl tl--yellow"></div>
          <div class="tl tl--green"></div>
        </div>
        <span class="mono term-title">EXECUTION_LOGS</span>
        <span v-if="jobId" class="mono job-badge">JOB: {{ jobId.slice(0,8).toUpperCase() }}</span>
      </div>
      <div class="term-header-right">
        <span class="mono status-label" :class="`sl--${status}`">
          STATUS: {{ statusLabel }}
        </span>
        <span class="mono version-label">v1.0.4-stable</span>
        <button v-if="logs.length" class="clear-btn mono" @click="$emit('clear')">CLEAR</button>
      </div>
    </div>

    <!-- Progress bar -->
    <div v-if="status === 'processing'" class="progress-track">
      <div class="progress-fill" :style="{ width: progress + '%' }"></div>
    </div>

    <!-- Terminal body -->
    <div class="term-body" ref="termBody">
      <!-- Boot sequence for idle -->
      <template v-if="status === 'idle'">
        <div v-for="(line, i) in bootLines" :key="i" class="log-line" :style="{ animationDelay: `${i * 0.08}s` }">
          <span class="log-ts">{{ line.ts }}</span>
          <span class="log-text" :class="`lt--${line.type}`">{{ line.text }}</span>
        </div>
        <div class="log-line" style="animation-delay:0.4s">
          <span class="log-ts">{{ nowTs }}</span>
          <span class="log-text lt--primary">SYSTEM_IDLE...</span>
          <span class="terminal-cursor"></span>
        </div>
      </template>

      <!-- Live logs -->
      <template v-else>
        <div v-for="log in logs" :key="log.id" class="log-line">
          <span class="log-ts">{{ log.ts }}</span>
          <span class="log-text" :class="`lt--${log.type}`">{{ log.text }}</span>
        </div>
        <div v-if="status === 'processing'" class="log-line">
          <span class="log-ts">{{ nowTs }}</span>
          <span class="log-text lt--primary">PROCESSING</span>
          <span class="terminal-cursor"></span>
        </div>
      </template>

      <!-- Error state -->
      <div v-if="status === 'failed' && error" class="error-block mono">
        <span class="material-symbols-outlined" style="font-size:16px;color:var(--error)">error</span>
        {{ error }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted } from 'vue'

const props = defineProps({
  status:   { type: String, default: 'idle' },
  logs:     { type: Array,  default: () => [] },
  jobId:    { type: String, default: null },
  error:    { type: String, default: null },
  progress: { type: Number, default: 0 },
})
defineEmits(['clear'])

const termBody = ref(null)

const now = ref(new Date())
const nowTs = computed(() => {
  const d = now.value
  return `[${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}:${String(d.getSeconds()).padStart(2,'0')}]`
})
setInterval(() => now.value = new Date(), 1000)

const bootLines = [
  { ts: '[09:41:00]', text: 'NEURAL_SHELL_CORE v1.0.4 initialized', type: 'success' },
  { ts: '[09:41:01]', text: 'CORE_LLM_CONNECTED: GEMINI-PRO-VISION', type: 'info' },
  { ts: '[09:41:02]', text: 'VECTOR_STORE: READY', type: 'info' },
  { ts: '[09:41:02]', text: 'Waiting for configuration input...', type: 'muted' },
]

const statusLabel = computed(() => {
  const map = { idle:'IDLE', connecting:'CONNECTING', processing:'RUNNING', completed:'SUCCESS', failed:'FAILED' }
  return map[props.status] || props.status.toUpperCase()
})

// Auto-scroll to bottom on new logs
watch(() => props.logs.length, async () => {
  await nextTick()
  if (termBody.value) termBody.value.scrollTop = termBody.value.scrollHeight
})
</script>

<style scoped>
.terminal {
  display: flex; flex-direction: column;
  background: var(--surface-container-lowest);
  border: 1px solid var(--outline-variant);
  border-radius: 4px; overflow: hidden;
  transition: border-color 0.3s;
  height: 100%;
}
.terminal--processing { border-color: rgba(208,188,255,0.4); }
.terminal--completed  { border-color: rgba(78,222,163,0.4); }
.terminal--failed     { border-color: rgba(255,180,171,0.4); }

.term-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 14px;
  background: var(--surface-container);
  border-bottom: 1px solid var(--outline-variant);
  flex-shrink: 0;
}
.term-header-left  { display: flex; align-items: center; gap: 12px; }
.term-header-right { display: flex; align-items: center; gap: 14px; }

.traffic-lights { display: flex; gap: 5px; }
.tl { width: 10px; height: 10px; border-radius: 50%; }
.tl--red    { background: rgba(255,180,171,0.5); }
.tl--yellow { background: rgba(208,188,255,0.3); }
.tl--green  { background: rgba(78,222,163,0.5); }

.term-title  { font-size: 11px; letter-spacing: 0.08em; color: var(--on-surface-variant); }
.job-badge   { font-size: 10px; color: var(--primary); background: rgba(208,188,255,0.08); border: 1px solid rgba(208,188,255,0.2); padding: 1px 7px; border-radius: 2px; }

.status-label { font-size: 10px; letter-spacing: 0.05em; }
.sl--idle       { color: var(--outline); }
.sl--connecting { color: var(--tertiary); }
.sl--processing { color: var(--primary); animation: pulse-glow 2s infinite; }
.sl--completed  { color: var(--secondary); }
.sl--failed     { color: var(--error); }
.version-label  { font-size: 10px; color: var(--outline); }
.clear-btn      { background: none; border: 1px solid var(--outline-variant); color: var(--outline); font-size: 10px; letter-spacing: 0.05em; padding: 2px 8px; border-radius: 2px; cursor: pointer; transition: all 0.2s; }
.clear-btn:hover { border-color: var(--outline); color: var(--on-surface-variant); }

.progress-track {
  height: 2px; background: var(--outline-variant); flex-shrink: 0;
}
.progress-fill {
  height: 100%; background: var(--primary);
  transition: width 0.5s ease; box-shadow: 0 0 8px rgba(208,188,255,0.6);
}

.term-body {
  flex: 1; overflow-y: auto; padding: 14px;
  display: flex; flex-direction: column; gap: 3px;
  font-family: 'JetBrains Mono', monospace; font-size: 13px; line-height: 1.7;
}

.log-line { display: flex; gap: 14px; align-items: baseline; animation: logEntry 0.3s ease-out forwards; }
.log-ts   { color: var(--on-tertiary-fixed-variant); flex-shrink: 0; font-size: 11px; }
.log-text { flex: 1; word-break: break-word; }

.lt--success { color: var(--secondary); }
.lt--primary { color: var(--primary); }
.lt--error   { color: var(--error); }
.lt--info    { color: var(--on-surface); }
.lt--muted   { color: var(--on-surface-variant); }

.error-block {
  display: flex; align-items: flex-start; gap: 8px;
  margin-top: 8px; padding: 12px;
  background: rgba(255,180,171,0.06); border: 1px solid rgba(255,180,171,0.2);
  border-radius: 4px; color: var(--error); font-size: 12px; line-height: 1.5;
}
</style>
