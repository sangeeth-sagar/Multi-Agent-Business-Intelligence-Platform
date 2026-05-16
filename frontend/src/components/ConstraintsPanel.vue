<template>
  <section class="panel glass-panel">
    <div class="panel-header">
      <span class="material-symbols-outlined" style="color:var(--primary);font-size:20px">rule</span>
      <h2 class="mono panel-title">CONSTRAINTS</h2>
    </div>
    <p class="mono hint">Click any template to load it into the constraints field.</p>
    <div class="template-list">
      <div v-for="(tpl, i) in templates" :key="i" class="template-card glass-panel">
        <div class="tpl-header mono">
          <span class="tpl-name">{{ tpl.name }}</span>
          <button class="use-btn mono" @click="$emit('use-template', tpl.body)">USE →</button>
        </div>
        <pre class="tpl-body mono">{{ tpl.body }}</pre>
      </div>
    </div>
  </section>
</template>

<script setup>
defineEmits(['use-template'])
const templates = [
  { name: 'BUDGET_CONSTRAINED',  body: '- Budget limit: $10,000\n- Launch in 90 days\n- No paid ads' },
  { name: 'ENTERPRISE_GRADE',    body: '- Max latency: 200ms\n- SOC2 compliance required\n- Human-in-the-loop for escalations' },
  { name: 'INDIA_MARKET',        body: '- Target metro cities only\n- Support Hindi and English\n- UPI payment integration' },
  { name: 'LEAN_STARTUP',        body: '- Zero budget marketing\n- MVP in 30 days\n- Founder-led sales only' },
]
</script>

<style scoped>
.panel        { display:flex;flex-direction:column;gap:16px;padding:20px;height:100%;overflow-y:auto; }
.panel-header { display:flex;align-items:center;gap:10px; }
.panel-title  { font-size:13px;letter-spacing:0.08em;color:var(--primary); }
.hint         { font-size:11px;color:var(--on-surface-variant);line-height:1.6; }
.template-list{ display:flex;flex-direction:column;gap:10px; }
.template-card{ padding:14px;border-radius:4px; }
.tpl-header   { display:flex;justify-content:space-between;align-items:center;margin-bottom:8px; }
.tpl-name     { font-size:11px;color:var(--secondary);letter-spacing:0.06em; }
.use-btn      { font-size:10px;padding:3px 12px;background:var(--primary);color:var(--on-primary);border:none;border-radius:2px;cursor:pointer;transition:opacity 0.2s; }
.use-btn:hover{ opacity:0.85; }
.tpl-body     { font-size:12px;color:var(--on-surface);white-space:pre-wrap;line-height:1.7;margin:0; }
</style>