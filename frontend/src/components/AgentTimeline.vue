<template>
  <div class="agent-timeline">
    <div class="timeline-container">
      <div
        v-for="(agent, index) in agents"
        :key="agent.key"
        class="timeline-node"
        :class="getNodeClass(agent.key)"
      >
        <div class="node-dot">
          <span v-if="getNodeStatus(agent.key) === 'running'" class="pulse"></span>
        </div>
        <div class="node-label">{{ agent.label }}</div>
        <div v-if="getLatency(agent.key)" class="node-latency">{{ getLatency(agent.key) }}</div>
        <div v-if="index < agents.length - 1" class="node-connector" :class="{ active: isConnectorActive(index) }"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  traces: {
    type: Array,
    default: () => []
  }
})

const agents = [
  { key: 'OrchestratorAgent', label: 'Orchestrator' },
  { key: 'MemoryAgent', label: 'Memory' },
  { key: 'ResearchAgent', label: 'Research' },
  { key: 'StrategyAgent', label: 'Strategy' },
  { key: 'CriticAgent', label: 'Critic' },
  { key: 'PlannerAgent', label: 'Planner' },
  { key: 'QAAgent', label: 'QA' },
  { key: 'FormatterAgent', label: 'Formatter' },
]

const getNodeStatus = (agentKey) => {
  const agentTraces = props.traces.filter(t => t.agent === agentKey)
  if (agentTraces.length === 0) return 'pending'

  const lastTrace = agentTraces[agentTraces.length - 1]
  if (lastTrace.status === 'completed' || lastTrace.status === 'success') return 'success'
  if (lastTrace.status === 'error') return 'error'
  if (lastTrace.status === 'started') return 'running'

  return 'pending'
}

const getNodeClass = (agentKey) => {
  return `status-${getNodeStatus(agentKey)}`
}

const getLatency = (agentKey) => {
  const agentTraces = props.traces.filter(t => t.agent === agentKey && t.latency_ms)
  if (agentTraces.length === 0) return null
  const lastWithLatency = agentTraces.find(t => t.latency_ms > 0)
  if (!lastWithLatency) return null
  return `${(lastWithLatency.latency_ms / 1000).toFixed(1)}s`
}

const isConnectorActive = (index) => {
  const currentAgent = agents[index].key
  const currentStatus = getNodeStatus(currentAgent)
  // Connector is active as long as current node completed successfully
  return currentStatus === 'success'
}
</script>

<style scoped>
.agent-timeline {
  width: 100%;
  padding: 16px 0;
  overflow-x: auto;
}

.timeline-container {
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
  min-width: max-content;
  gap: 0;
}

.timeline-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  min-width: 80px;
}

.node-dot {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: var(--surface-container-highest, #3a3a3a);
  border: 2px solid var(--outline, #666);
  position: relative;
}

.node-dot .pulse {
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border-radius: 50%;
  background: var(--primary, #6366f1);
  opacity: 0.4;
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0% { transform: scale(1); opacity: 0.4; }
  50% { transform: scale(1.3); opacity: 0.2; }
  100% { transform: scale(1); opacity: 0.4; }
}

.status-success .node-dot {
  background: var(--success, #22c55e);
  border-color: var(--success, #22c55e);
}

.status-error .node-dot {
  background: var(--error, #ef4444);
  border-color: var(--error, #ef4444);
}

.status-running .node-dot {
  background: var(--secondary, #f59e0b);
  border-color: var(--secondary, #f59e0b);
}

.node-label {
  font-size: 11px;
  color: var(--on-surface, #e5e5e5);
  margin-top: 6px;
  text-align: center;
  white-space: nowrap;
}

.node-latency {
  font-size: 10px;
  color: var(--on-surface-variant, #a3a3a3);
  margin-top: 2px;
}

.node-connector {
  position: absolute;
  top: 8px;
  left: calc(50% + 10px);
  width: calc(100% - 20px);
  height: 2px;
  background: var(--outline, #666);
}

.node-connector.active {
  background: var(--success, #22c55e);
}
</style>