<template>
  <section class="panel glass-panel">
    <div class="panel-header">
      <span class="material-symbols-outlined" style="color:var(--primary);font-size:20px">history</span>
      <h2 class="mono panel-title">HISTORY</h2>
      <button class="refresh-btn mono" @click="load" :disabled="loading">
        {{ loading ? '...' : '↻ REFRESH' }}
      </button>
    </div>

    <div v-if="serverJobs.length === 0 && jobs.length === 0" class="empty mono">
      NO_JOBS_YET — run a workflow to see history here.
    </div>

    <div class="job-list">
      <div v-for="job in serverJobs" :key="job.job_id" class="job-card glass-panel">
        <div class="job-top">
          <span class="mono job-id">#{{ job.job_id.slice(0,8).toUpperCase() }}</span>
          <span class="mono job-status" :class="`js--${job.status}`">{{ job.status.toUpperCase() }}</span>
          <span class="mono job-time">{{ job.created_at?.slice(0,19).replace('T',' ') }}</span>
          <span v-if="job.qa_score" class="mono qa-pill">QA {{ (job.qa_score*100).toFixed(0) }}%</span>
        </div>
        <p class="job-prompt">{{ job.prompt_preview }}</p>
      </div>

      <div
        v-for="job in jobs"
        :key="job.job_id + '-mem'"
        class="job-card glass-panel session-card"
        @click="$emit('restore', job)"
      >
        <div class="job-top">
          <span class="mono job-id">#{{ job.job_id.slice(0,8).toUpperCase() }}</span>
          <span class="mono job-status" :class="`js--${job.status}`">{{ job.status.toUpperCase() }}</span>
          <span class="mono job-time">{{ job.timestamp }}</span>
          <span class="mono session-tag">SESSION</span>
        </div>
        <p class="job-prompt">{{ job.prompt?.slice(0,120) }}</p>
        <div class="restore-hint mono">CLICK TO RESTORE RESULT →</div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useHistory } from '../composables/usePlanJob'

const props = defineProps({
  jobs: { type: Array, default: () => [] }
})
defineEmits(['restore'])

const { history: serverJobs, loading, fetchHistory } = useHistory()

async function load() { await fetchHistory() }
onMounted(load)
</script>

<style scoped>
.panel        { display:flex;flex-direction:column;gap:14px;padding:20px;height:100%;overflow-y:auto; }
.panel-header { display:flex;align-items:center;gap:10px; }
.panel-title  { font-size:13px;letter-spacing:0.08em;color:var(--primary);flex:1; }
.refresh-btn  { font-size:10px;padding:3px 10px;background:none;border:1px solid var(--outline-variant);color:var(--on-surface-variant);border-radius:2px;cursor:pointer;transition:all 0.2s; }
.refresh-btn:hover{ border-color:var(--outline);color:var(--on-surface); }
.empty        { font-size:11px;color:var(--on-surface-variant);padding:40px 0;text-align:center; }
.job-list     { display:flex;flex-direction:column;gap:8px; }
.job-card     { padding:12px 14px;border-radius:4px; }
.session-card { cursor:pointer;transition:border-color 0.2s; }
.session-card:hover { border-color:var(--primary) !important; }
.job-top      { display:flex;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap; }
.job-id       { font-size:11px;color:var(--primary); }
.job-status   { font-size:10px;padding:1px 7px;border-radius:2px; }
.js--completed{ background:rgba(78,222,163,0.1);color:var(--secondary);border:1px solid rgba(78,222,163,0.2); }
.js--failed   { background:rgba(255,180,171,0.1);color:var(--error);border:1px solid rgba(255,180,171,0.2); }
.js--processing{ background:rgba(208,188,255,0.1);color:var(--primary);border:1px solid rgba(208,188,255,0.2); }
.job-time     { font-size:10px;color:var(--outline);margin-left:auto; }
.qa-pill      { font-size:10px;padding:1px 7px;background:rgba(78,222,163,0.08);color:var(--secondary);border:1px solid rgba(78,222,163,0.15);border-radius:2px; }
.session-tag  { font-size:9px;padding:1px 5px;background:rgba(208,188,255,0.08);color:var(--primary);border:1px solid rgba(208,188,255,0.15);border-radius:2px; }
.job-prompt   { font-size:12px;color:var(--on-surface-variant);line-height:1.5;margin:0 0 6px; }
.restore-hint { font-size:10px;color:var(--outline);letter-spacing:0.05em; }
</style>