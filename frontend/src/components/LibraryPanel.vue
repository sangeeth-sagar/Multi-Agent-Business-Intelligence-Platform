<template>
  <section class="panel glass-panel">
    <div class="panel-header">
      <span class="material-symbols-outlined" style="color:var(--primary);font-size:20px">inventory_2</span>
      <h2 class="mono panel-title">LIBRARY</h2>
    </div>
    <p class="mono hint">Pre-built scenarios. Click LOAD to fill the generator.</p>
    <div class="lib-grid">
      <div
        v-for="(s, i) in scenarios"
        :key="i"
        class="scenario-card glass-panel"
      >
        <div class="sc-icon material-symbols-outlined">{{ s.icon }}</div>
        <div class="sc-name mono">{{ s.name }}</div>
        <p class="sc-desc">{{ s.desc }}</p>
        <div class="sc-footer">
          <span class="sc-tag mono">{{ s.tag }}</span>
          <button class="load-btn mono" @click="$emit('load', s.prompt)">LOAD →</button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
defineEmits(['load'])
const scenarios = [
  { icon:'fitness_center', name:'FITNESS_APP_INDIA',  tag:'B2C · HEALTH-TECH', desc:'AI fitness app for working professionals in India.',
    prompt:'We are launching an AI-powered fitness app for working professionals in India. Create a GTM strategy, competitor analysis, pricing strategy, content plan, and growth experiments.' },
  { icon:'support_agent',  name:'CUSTOMER_SUPPORT_AI', tag:'B2B · SAAS',       desc:'Automated customer support triage with sentiment escalation.',
    prompt:'Build an AI customer support triage system that routes tickets by sentiment, escalates negative cases to humans, and auto-resolves common issues. Include GTM, pricing, and growth plan.' },
  { icon:'storefront',     name:'D2C_ECOMMERCE',       tag:'D2C · RETAIL',     desc:'Direct-to-consumer e-commerce brand launch strategy.',
    prompt:'We are launching a D2C skincare brand targeting urban Indian women aged 25-40. Create a GTM strategy, competitor analysis, pricing, content plan, and 90-day growth experiments.' },
  { icon:'school',         name:'EDTECH_B2B_INDIA',    tag:'B2B · EDTECH',     desc:'B2B EdTech SaaS platform for schools and colleges in India.',
    prompt:'We are building a B2B EdTech SaaS for schools and colleges in India. Create a GTM strategy, competitor analysis, pricing tiers, content plan, and growth experiments.' },
]
</script>

<style scoped>
.panel      { display:flex;flex-direction:column;gap:16px;padding:20px;height:100%;overflow-y:auto; }
.panel-header{ display:flex;align-items:center;gap:10px; }
.panel-title { font-size:13px;letter-spacing:0.08em;color:var(--primary); }
.hint        { font-size:11px;color:var(--on-surface-variant);line-height:1.6; }
.lib-grid    { display:grid;grid-template-columns:1fr 1fr;gap:10px; }
.scenario-card{ padding:16px;border-radius:4px;display:flex;flex-direction:column;gap:8px;transition:border-color 0.2s; }
.scenario-card:hover{ border-color:var(--primary) !important; }
.sc-icon     { font-size:22px;color:var(--primary); }
.sc-name     { font-size:11px;color:var(--secondary);letter-spacing:0.06em; }
.sc-desc     { font-size:12px;color:var(--on-surface-variant);line-height:1.5;margin:0;flex:1; }
.sc-footer   { display:flex;align-items:center;justify-content:space-between;margin-top:4px; }
.sc-tag      { font-size:10px;color:var(--outline); }
.load-btn    { font-size:10px;padding:3px 12px;background:var(--primary);color:var(--on-primary);border:none;border-radius:2px;cursor:pointer;transition:opacity 0.2s; }
.load-btn:hover{ opacity:0.85; }
</style>