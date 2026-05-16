<template>
  <div class="app-root">
    <div class="bg-glow bg-glow--primary"></div>
    <div class="bg-glow bg-glow--secondary"></div>

    <AppNavbar :healthy="healthy" />
    <AppSidebar
      :active="activePage"
      :generating="status === 'processing' || status === 'connecting'"
      @navigate="activePage = $event"
      @generate="triggerGenerate"
      @system-health="showHealthModal = true"
    />

    <main class="main-canvas">
      <div class="content-grid">

        <!-- LEFT: page-driven panel -->
        <section class="left-col">
          <ConfigPanel
            v-if="activePage === 'scenarios'"
            :loading="status === 'processing' || status === 'connecting'"
            :disabled="status === 'processing' || status === 'connecting'"
            :can-reset="status !== 'idle'"
            :goals="result?.extracted_goals || []"
            ref="configRef"
            @submit="handleSubmit"
            @reset="handleReset"
          />
          <ConstraintsPanel
            v-else-if="activePage === 'constraints'"
            @use-template="handleUseTemplate"
          />
          <HistoryPanel
            v-else-if="activePage === 'history'"
            :jobs="jobHistory"
            @restore="handleRestore"
          />
          <LibraryPanel
            v-else-if="activePage === 'library'"
            @load="handleLibraryLoad"
          />
        </section>

        <!-- RIGHT: Terminal + output -->
        <section class="right-col">
          <div class="workflow-toggle">
            <button @click="showWorkflow = !showWorkflow" class="toggle-btn">
              {{ showWorkflow ? '▼ Hide' : '▶ Show' }} Workflow Graph
            </button>
          </div>

          <Transition name="slide-down">
            <WorkflowGraph v-if="showWorkflow" class="workflow-graph-section" />
          </Transition>

          <AgentTimeline :traces="traces" class="agent-timeline-section" />

          <ExecutionTerminal
            :status="status"
            :logs="logs"
            :job-id="jobId"
            :error="error"
            :progress="progress"
            :class="result ? 'terminal-compact' : 'terminal-full'"
            @clear="clearLogs"
          />

          <Transition name="slide-up">
            <PlanOutput
              v-if="status === 'completed' && result"
              :result="result"
              class="plan-output-area"
            />
          </Transition>

          <StatsBar
            :status="status"
            :job-id="jobId"
            :log-count="logs.length"
            :started-at="startedAt"
            :ended-at="endedAt"
            :result="result"
          />
        </section>

      </div>
    </main>

    <AppFooter />
    <SystemHealthModal v-if="showHealthModal" @close="showHealthModal = false" />
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import AppNavbar         from './components/AppNavbar.vue'
import AppSidebar        from './components/AppSidebar.vue'
import AppFooter         from './components/AppFooter.vue'
import ConfigPanel       from './components/ConfigPanel.vue'
import ConstraintsPanel  from './components/ConstraintsPanel.vue'
import HistoryPanel      from './components/HistoryPanel.vue'
import LibraryPanel      from './components/LibraryPanel.vue'
import ExecutionTerminal from './components/ExecutionTerminal.vue'
import PlanOutput        from './components/PlanOutput.vue'
import StatsBar          from './components/StatsBar.vue'
import AgentTimeline     from './components/AgentTimeline.vue'
import WorkflowGraph     from './components/WorkflowGraph.vue'
import SystemHealthModal from './components/SystemHealthModal.vue'
import { usePlanJob }    from './composables/usePlanJob'
import { useHealth }     from './composables/useHealth'

const { healthy }                                                              = useHealth()
const { status, jobId, logs, traces, result, error, progress, generate, reset, clearLogs } = usePlanJob()

const activePage   = ref('scenarios')
const configRef    = ref(null)
const startedAt    = ref(0)
const endedAt      = ref(0)
const showWorkflow = ref(false)
const jobHistory   = ref([])
const currentPrompt = ref('')
const showHealthModal = ref(false)

watch(status, (s) => {
  if (s === 'connecting') startedAt.value = Date.now()
  if (s === 'completed' || s === 'failed') {
    endedAt.value = Date.now()
    if (jobId.value) {
      jobHistory.value.unshift({
        job_id:    jobId.value,
        status:    s,
        prompt:    currentPrompt.value,
        timestamp: new Date().toLocaleString(),
        result:    result.value,
      })
    }
  }
})

async function handleSubmit(prompt, constraints) {
  currentPrompt.value = prompt
  await generate(prompt, constraints)
}

function handleReset() {
  reset()
  startedAt.value = 0
  endedAt.value   = 0
}

function triggerGenerate() {
  activePage.value = 'scenarios'
  nextTick(() => {
    configRef.value?.$el?.querySelector('.submit-btn')?.click()
  })
}

function handleUseTemplate(text) {
  activePage.value = 'scenarios'
  nextTick(() => {
    configRef.value?.setConstraints(text)
  })
}

function handleRestore(job) {
  result.value     = job.result
  activePage.value = 'scenarios'
}

function handleLibraryLoad(prompt) {
  activePage.value = 'scenarios'
  nextTick(() => {
    configRef.value?.setPrompt(prompt)
  })
}
</script>

<style scoped>
.app-root { min-height: 100vh; position: relative; overflow-x: hidden; }
.bg-glow { position: fixed; pointer-events: none; z-index: 0; border-radius: 50%; filter: blur(120px); }
.bg-glow--primary  { width: 600px; height: 600px; top: -15%; right: -10%; background: rgba(208,188,255,0.06); }
.bg-glow--secondary{ width: 500px; height: 500px; bottom: -10%; left: -5%; background: rgba(78,222,163,0.04); }
.main-canvas { margin-left: 240px; padding-top: 56px; padding-bottom: 36px; min-height: 100vh; position: relative; z-index: 1; }
.content-grid { display: grid; grid-template-columns: 420px 1fr; gap: 20px; padding: 20px 24px; max-width: 1440px; height: calc(100vh - 56px - 36px); }
.left-col  { display: flex; flex-direction: column; }
.right-col { display: flex; flex-direction: column; gap: 14px; min-height: 0; }
.terminal-full    { flex: 1; min-height: 0; }
.terminal-compact { height: 260px; flex-shrink: 0; }
.plan-output-area { flex: 1; min-height: 0; }
.workflow-toggle { margin-bottom: 8px; }
.toggle-btn { background: var(--surface-container,#2a2a2a); border: 1px solid var(--outline,#555); color: var(--on-surface,#e5e5e5); padding: 8px 16px; border-radius: 4px; cursor: pointer; font-size: 13px; }
.toggle-btn:hover { background: var(--surface-container-high,#333); }
.workflow-graph-section { max-height: 300px; overflow: auto; }
.agent-timeline-section { margin: 8px 0; }
.slide-up-enter-active { animation: fadeIn 0.45s ease-out; }
.slide-up-leave-active { animation: fadeIn 0.25s ease-in reverse; }
.slide-down-enter-active { animation: fadeIn 0.3s ease-out; }
.slide-down-leave-active { animation: fadeIn 0.2s ease-in reverse; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@media (max-width: 1024px) { .content-grid { grid-template-columns: 1fr; } .main-canvas { margin-left: 0; } }
@media (max-width: 768px) { .content-grid { padding: 12px 16px; height: auto; } .terminal-compact { height: 200px; } }
</style>