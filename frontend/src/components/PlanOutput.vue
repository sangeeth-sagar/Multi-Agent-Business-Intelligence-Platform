<template>
  <div class="plan-output glass-panel">
    <!-- Header -->
    <div class="output-header">
      <div class="output-header-left">
        <span class="material-symbols-outlined" style="color:var(--secondary);font-size:16px">check_circle</span>
        <h3 class="mono output-title">PLAN_OUTPUT</h3>
        <span v-if="result.structured_json?.timeline" class="mono timeline-badge">
          {{ result.structured_json.timeline }}
        </span>
      </div>
      <div class="output-header-right">
        <button class="action-btn mono" @click="copyMarkdown">
          <span class="material-symbols-outlined" style="font-size:14px">{{ copied ? 'check' : 'content_copy' }}</span>
          {{ copied ? 'COPIED!' : 'COPY_MD' }}
        </button>
        <button class="action-btn mono" @click="downloadMarkdown">
          <span class="material-symbols-outlined" style="font-size:14px">download</span>
          EXPORT
        </button>
      </div>
    </div>

    <!-- Tabs -->
    <div class="output-tabs">
      <button
        v-for="tab in tabs" :key="tab.id"
        class="tab mono"
        :class="{ 'tab--active': activeTab === tab.id }"
        @click="activeTab = tab.id"
      >{{ tab.label }}</button>
    </div>

    <!-- Tab content -->
    <div class="output-body">
      <!-- Rendered markdown -->
      <div v-if="activeTab === 'rendered'" class="plan-prose" v-html="renderedMarkdown" />

      <!-- Raw markdown -->
      <div v-else-if="activeTab === 'raw'" class="raw-pane">
        <pre class="mono raw-code">{{ result.markdown_output }}</pre>
      </div>

      <!-- Structured JSON -->
      <div v-else-if="activeTab === 'json'" class="raw-pane">
        <pre class="mono raw-code">{{ JSON.stringify(result.structured_json, null, 2) }}</pre>
      </div>

      <!-- Goals -->
      <div v-else-if="activeTab === 'goals'" class="goals-pane">
        <p class="mono goals-heading">EXTRACTED_GOALS</p>
        <ul class="goals-list">
          <li v-for="(g, i) in result.extracted_goals" :key="i" class="goal-item">
            <span class="goal-num mono">{{ String(i+1).padStart(2,'0') }}</span>
            <span>{{ g }}</span>
          </li>
        </ul>

        <div v-if="result.structured_json?.phases" class="phases">
          <p class="mono goals-heading" style="margin-top:24px">EXECUTION_PHASES</p>
          <div v-for="(phase, pi) in result.structured_json.phases" :key="pi" class="phase-card">
            <div class="phase-header mono">
              <span class="phase-label">{{ phase.phase }}</span>
              <span class="phase-count">{{ phase.steps?.length || 0 }} steps</span>
            </div>
            <ul class="phase-steps">
              <li v-for="(s, si) in phase.steps" :key="si" class="phase-step">
                <span class="step-dot">▸</span> {{ s }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { marked } from 'marked'

const props = defineProps({
  result: { type: Object, required: true }
})

const activeTab = ref('rendered')
const copied    = ref(false)

const tabs = [
  { id: 'rendered', label: 'RENDERED' },
  { id: 'goals',    label: 'GOALS & PHASES' },
  { id: 'raw',      label: 'MARKDOWN' },
  { id: 'json',     label: 'JSON' },
]

const renderedMarkdown = computed(() =>
  props.result.markdown_output ? marked.parse(props.result.markdown_output) : '<p>No output</p>'
)

function copyMarkdown() {
  navigator.clipboard.writeText(props.result.markdown_output || '')
  copied.value = true
  setTimeout(() => copied.value = false, 2000)
}

function downloadMarkdown() {
  const blob = new Blob([props.result.markdown_output || ''], { type: 'text/markdown' })
  const a    = document.createElement('a')
  a.href     = URL.createObjectURL(blob)
  a.download = `workflow-plan-${props.result.job_id?.slice(0,8) || 'output'}.md`
  a.click()
}
</script>

<style scoped>
.plan-output {
  display: flex; flex-direction: column;
  border-radius: 4px; overflow: hidden;
  border-top: 2px solid var(--secondary);
  animation: fadeIn 0.4s ease-out;
  height: 100%;
}

.output-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 16px;
  background: var(--surface-container-high);
  border-bottom: 1px solid var(--outline-variant);
  flex-shrink: 0;
}
.output-header-left  { display: flex; align-items: center; gap: 8px; }
.output-header-right { display: flex; gap: 8px; }
.output-title        { font-size: 11px; letter-spacing: 0.08em; color: var(--secondary); text-transform: uppercase; }
.timeline-badge      { font-size: 10px; color: var(--primary); background: rgba(208,188,255,0.08); border: 1px solid rgba(208,188,255,0.2); padding: 1px 8px; border-radius: 2px; }

.action-btn {
  display: flex; align-items: center; gap: 5px;
  padding: 5px 10px; border-radius: 2px;
  background: var(--surface-variant); border: 1px solid var(--outline-variant);
  color: var(--on-surface); font-size: 10px; letter-spacing: 0.05em; cursor: pointer;
  transition: all 0.2s;
}
.action-btn:hover { border-color: var(--outline); background: var(--surface-container-highest); }

.output-tabs {
  display: flex; border-bottom: 1px solid var(--outline-variant);
  background: var(--surface-container); flex-shrink: 0;
}
.tab {
  padding: 8px 16px; background: none; border: none; border-bottom: 2px solid transparent;
  color: var(--on-surface-variant); font-size: 10px; letter-spacing: 0.06em;
  cursor: pointer; transition: all 0.2s; margin-bottom: -1px;
}
.tab:hover { color: var(--on-surface); }
.tab--active { color: var(--secondary); border-bottom-color: var(--secondary); }

.output-body { flex: 1; overflow-y: auto; padding: 20px; }

/* Raw / JSON pane */
.raw-pane { height: 100%; }
.raw-code {
  font-size: 12px; line-height: 1.7; color: var(--on-surface);
  white-space: pre-wrap; word-break: break-word;
  background: var(--surface-container-lowest);
  border: 1px solid var(--outline-variant);
  border-radius: 4px; padding: 16px;
}

/* Goals pane */
.goals-pane {}
.goals-heading { font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--secondary); margin-bottom: 12px; }
.goals-list { list-style: none; display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.goal-item { display: flex; align-items: baseline; gap: 12px; padding: 10px 14px; background: rgba(78,222,163,0.04); border: 1px solid rgba(78,222,163,0.12); border-radius: 2px; font-size: 14px; color: var(--on-surface); }
.goal-num  { color: var(--secondary); font-size: 11px; flex-shrink: 0; }

.phases { }
.phase-card { border: 1px solid var(--outline-variant); border-left: 2px solid var(--primary); border-radius: 2px; margin-bottom: 10px; overflow: hidden; }
.phase-header { display: flex; justify-content: space-between; align-items: center; padding: 8px 14px; background: rgba(208,188,255,0.05); border-bottom: 1px solid var(--outline-variant); }
.phase-label  { font-size: 11px; color: var(--primary); letter-spacing: 0.05em; }
.phase-count  { font-size: 10px; color: var(--outline); }
.phase-steps  { list-style: none; padding: 10px 14px; display: flex; flex-direction: column; gap: 5px; }
.phase-step   { font-size: 13px; color: var(--on-surface-variant); display: flex; align-items: baseline; gap: 8px; }
.step-dot     { color: var(--primary); font-size: 10px; flex-shrink: 0; }
</style>
