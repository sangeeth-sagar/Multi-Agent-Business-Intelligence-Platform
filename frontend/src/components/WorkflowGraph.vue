<template>
  <div class="workflow-graph">
    <svg :viewBox="`0 0 ${width} ${height}`" preserveAspectRatio="xMidYMid meet">
      <defs>
        <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
          <polygon points="0 0, 10 3.5, 0 7" fill="var(--outline, #666)" />
        </marker>
        <marker id="arrowhead-retry" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
          <polygon points="0 0, 10 3.5, 0 7" fill="var(--secondary, #f59e0b)" />
        </marker>
      </defs>

      <!-- Nodes -->
      <g v-for="node in nodes" :key="node.id">
        <rect
          :x="node.x"
          :y="node.y"
          :width="node.width"
          :height="node.height"
          rx="6"
          fill="var(--surface-container-high, #2a2a2a)"
          stroke="var(--outline, #555)"
          stroke-width="1"
        />
        <text
          :x="node.x + node.width/2"
          :y="node.y + node.height/2"
          text-anchor="middle"
          dominant-baseline="middle"
          fill="var(--on-surface, #e5e5e5)"
          font-size="11"
          font-family="system-ui, sans-serif"
        >
          {{ node.label }}
        </text>
      </g>

      <!-- Edges -->
      <line
        v-for="edge in edges"
        :key="`${edge.from}-${edge.to}`"
        :x1="edge.x1"
        :y1="edge.y1"
        :x2="edge.x2"
        :y2="edge.y2"
        stroke="var(--outline, #555)"
        stroke-width="1.5"
        :marker-end="edge.retry ? 'url(#arrowhead-retry)' : 'url(#arrowhead)'"
      />

      <!-- Retry edge (dashed) -->
      <line
        x1="340" y1="180"
        x2="180" y2="100"
        stroke="var(--secondary, #f59e0b)"
        stroke-width="1.5"
        stroke-dasharray="4,3"
        marker-end="url(#arrowhead-retry)"
      />
      <text
        x="260" y="135"
        fill="var(--secondary, #f59e0b)"
        font-size="9"
        font-family="system-ui, sans-serif"
      >
        retry (if fail)
      </text>
    </svg>
  </div>
</template>

<script setup>
const width = 500
const height = 280

const nodes = [
  { id: 'orchestrator', label: 'Orchestrator', x: 20, y: 40, width: 80, height: 30 },
  { id: 'memory', label: 'Memory\nRetrieve', x: 130, y: 40, width: 80, height: 30 },
  { id: 'research', label: 'Research', x: 240, y: 40, width: 80, height: 30 },
  { id: 'strategy', label: 'Strategy', x: 350, y: 40, width: 80, height: 30 },
  { id: 'critic', label: 'Critic', x: 350, y: 160, width: 80, height: 30 },
  { id: 'planner', label: 'Planner', x: 350, y: 240, width: 80, height: 30 },
  { id: 'qa', label: 'QA', x: 240, y: 240, width: 80, height: 30 },
  { id: 'formatter', label: 'Formatter', x: 130, y: 240, width: 80, height: 30 },
  { id: 'memory-store', label: 'Memory\nStore', x: 20, y: 240, width: 80, height: 30 },
]

const edges = [
  { from: 'orchestrator', to: 'memory', x1: 100, y1: 55, x2: 130, y2: 55 },
  { from: 'memory', to: 'research', x1: 210, y1: 55, x2: 240, y2: 55 },
  { from: 'research', to: 'strategy', x1: 320, y1: 55, x2: 350, y2: 55 },
  { from: 'strategy', to: 'critic', x1: 390, y1: 70, x2: 390, y2: 160 },
  { from: 'critic', to: 'planner', x1: 390, y1: 190, x2: 390, y2: 240 },
  { from: 'planner', to: 'qa', x1: 350, y1: 255, x2: 320, y2: 255 },
  { from: 'qa', to: 'formatter', x1: 240, y1: 255, x2: 210, y2: 255 },
  { from: 'formatter', to: 'memory-store', x1: 130, y1: 255, x2: 100, y2: 255 },
]
</script>

<style scoped>
.workflow-graph {
  width: 100%;
  max-width: 100%;
  overflow: auto;
  background: var(--surface-container-lowest, #1a1a1a);
  border-radius: 8px;
  padding: 12px;
}

svg {
  width: 100%;
  min-width: 450px;
  height: auto;
  display: block;
}

text {
  pointer-events: none;
}
</style>