<template>
  <section class="config-panel glass-panel">
    <div class="panel-header">
      <span class="material-symbols-outlined" style="color:var(--primary);font-size:20px">settings_input_component</span>
      <h1 class="mono panel-title">CONFIGURATION</h1>
    </div>

    <div class="fields">
      <div class="field">
        <label class="mono field-label">Business Scenario / Goal</label>
        <textarea
          v-model="localPrompt"
          class="field-input"
          :disabled="disabled"
          placeholder="Describe the high-level business logic or workflow target...&#10;e.g., Automated Customer Support Triage with Sentiment Analysis escalation."
          rows="8"
        />
        <div class="field-meta mono">{{ localPrompt.length }} chars</div>
      </div>

      <div class="field">
        <label class="mono field-label">Specific Constraints <span class="optional">(optional)</span></label>
        <textarea
          v-model="localConstraints"
          class="field-input field-input--mono"
          :disabled="disabled"
          placeholder="- Max latency: 200ms&#10;- Budget limit: $0.05/call&#10;- Human-in-the-loop for Negative Sentiment"
          rows="5"
        />
      </div>
    </div>

    <!-- Status badges showing extracted goals -->
    <div v-if="goals.length" class="goals-section">
      <p class="mono goals-label">EXTRACTED_GOALS</p>
      <div class="goals-chips">
        <span v-for="(g, i) in goals" :key="i" class="goal-chip mono">{{ g }}</span>
      </div>
    </div>

    <div class="panel-action">
      <button
        class="submit-btn"
        :class="{ 'submit-btn--loading': loading }"
        :disabled="disabled || !localPrompt.trim()"
        @click="$emit('submit', localPrompt, localConstraints)"
      >
        <span v-if="loading" class="submit-spinner"></span>
        <span v-else class="material-symbols-outlined" style="font-size:18px">play_arrow</span>
        <span>{{ loading ? 'PROCESSING...' : 'INITIATE GENERATION' }}</span>
        <div class="btn-shimmer"></div>
      </button>

      <button v-if="canReset" class="reset-btn mono" @click="handleReset">
        <span class="material-symbols-outlined" style="font-size:14px">refresh</span>
        RESET
      </button>

      <p class="auth-line mono">AUTH_TOKEN: VERIFIED // SEQUENCE_READY</p>
    </div>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  loading:    { type: Boolean, default: false },
  disabled:   { type: Boolean, default: false },
  canReset:   { type: Boolean, default: false },
  goals:      { type: Array,   default: () => [] },
})
const emit = defineEmits(['submit', 'reset'])

const localPrompt      = ref('')
const localConstraints = ref('')

function handleReset() {
  localPrompt.value      = ''
  localConstraints.value = ''
  emit('reset')
}

defineExpose({
  setPrompt(text) { localPrompt.value = text },
  setConstraints(text) { localConstraints.value = text },
})
</script>

<style scoped>
.config-panel {
  display: flex; flex-direction: column; gap: 20px;
  padding: 20px; border-radius: 4px;
  border-left: 2px solid var(--primary);
  height: 100%;
}

.panel-header { display: flex; align-items: center; gap: 10px; }
.panel-title  { font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--on-surface); }

.fields { display: flex; flex-direction: column; gap: 16px; flex: 1; }

.field { display: flex; flex-direction: column; gap: 6px; }
.field-label {
  font-size: 10px; text-transform: uppercase; letter-spacing: 0.07em;
  color: var(--on-surface-variant);
}
.optional { color: var(--outline); text-transform: none; letter-spacing: 0; font-size: 9px; }

.field-input {
  width: 100%; resize: none;
  background: var(--surface-container-lowest);
  border: 1px solid var(--outline-variant);
  border-radius: 2px; padding: 12px;
  color: var(--on-surface); font-family: 'Inter', sans-serif; font-size: 14px; line-height: 1.6;
  outline: none; transition: border-color 0.2s;
}
.field-input::placeholder { color: var(--on-tertiary-fixed-variant); }
.field-input:focus { border-color: var(--primary); }
.field-input:disabled { opacity: 0.5; cursor: not-allowed; }
.field-input--mono { font-family: 'JetBrains Mono', monospace; font-size: 13px; }

.field-meta { font-size: 9px; color: var(--outline); text-align: right; }

.goals-section { border-top: 1px solid var(--outline-variant); padding-top: 12px; }
.goals-label   { font-size: 10px; letter-spacing: 0.07em; color: var(--secondary); margin-bottom: 8px; }
.goals-chips   { display: flex; flex-wrap: wrap; gap: 6px; }
.goal-chip {
  font-size: 10px; padding: 3px 10px;
  background: rgba(78,222,163,0.08); color: var(--secondary);
  border: 1px solid rgba(78,222,163,0.25); border-radius: 2px;
  letter-spacing: 0.04em;
}

.panel-action { display: flex; flex-direction: column; gap: 8px; margin-top: auto; }

.submit-btn {
  position: relative; overflow: hidden;
  display: flex; align-items: center; justify-content: center; gap: 8px;
  width: 100%; padding: 14px;
  background: var(--primary); color: var(--on-primary);
  border: none; border-radius: 2px; cursor: pointer;
  font-size: 14px; font-weight: 600; letter-spacing: -0.01em;
  transition: box-shadow 0.25s, opacity 0.2s, transform 0.1s;
}
.submit-btn:not(:disabled):hover { box-shadow: 0 0 28px rgba(208,188,255,0.4); }
.submit-btn:not(:disabled):active { transform: scale(0.985); }
.submit-btn:disabled { opacity: 0.45; cursor: not-allowed; }
.submit-btn--loading { opacity: 0.8; }

.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.12) 50%, transparent 100%);
  background-size: 200% 100%;
  transform: translateX(-100%);
  transition: none;
}
.submit-btn:not(:disabled):hover .btn-shimmer {
  animation: shimmer 0.6s ease forwards;
}

.submit-spinner {
  width: 14px; height: 14px;
  border: 2px solid rgba(60,0,145,0.3); border-top-color: var(--on-primary);
  border-radius: 50%; animation: spin 0.8s linear infinite;
}

.reset-btn {
  display: flex; align-items: center; justify-content: center; gap: 6px;
  width: 100%; padding: 8px;
  background: none; border: 1px solid var(--outline-variant);
  border-radius: 2px; color: var(--on-surface-variant);
  font-size: 10px; letter-spacing: 0.07em; cursor: pointer;
  transition: all 0.2s;
}
.reset-btn:hover { border-color: var(--outline); color: var(--on-surface); }

.auth-line { font-size: 10px; color: var(--outline); text-align: center; opacity: 0.6; }
</style>
