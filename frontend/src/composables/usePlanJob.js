import { ref, readonly } from 'vue'

export function usePlanJob() {
  const status    = ref('idle')
  const jobId     = ref(null)
  const logs      = ref([])
  const traces    = ref([])
  const result    = ref(null)
  const error     = ref(null)
  const progress  = ref(0)

  let ws = null

  function _addLog(text, type = 'info') {
    const now = new Date()
    const ts = `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}:${String(now.getSeconds()).padStart(2,'0')}`
    logs.value.push({ ts, text, type, id: Date.now() + Math.random() })
  }

  function _logType(msg) {
    if (msg.toLowerCase().includes('error') || msg.toLowerCase().includes('fail')) return 'error'
    if (msg.toLowerCase().includes('complete') || msg.toLowerCase().includes('success')) return 'success'
    if (msg.toLowerCase().includes('start') || msg.toLowerCase().includes('generat')) return 'primary'
    return 'info'
  }

  async function generate(userPrompt, constraints = '') {
    status.value    = 'connecting'
    jobId.value     = null
    logs.value      = []
    traces.value    = []
    result.value    = null
    error.value     = null
    progress.value  = 0

    const fullPrompt = constraints.trim()
      ? `${userPrompt}\n\nConstraints:\n${constraints}`
      : userPrompt

    _addLog('Initiating plan generation sequence...', 'primary')

    let data
    try {
      const res = await fetch('/api/v1/plan/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_prompt: fullPrompt })
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      data = await res.json()
    } catch (e) {
      error.value  = `Failed to create job: ${e.message}`
      status.value = 'failed'
      _addLog(`[ERROR] ${error.value}`, 'error')
      return
    }

    jobId.value  = data.job_id
    status.value = 'processing'
    _addLog(`JOB_CREATED: ${data.job_id}`, 'primary')
    _addLog('Connecting to live execution stream...', 'info')

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/plan/${data.job_id}`
    ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      _addLog('STREAM_CONNECTED. Awaiting agent output...', 'success')
    }

    ws.onmessage = (e) => {
      let parsed = null
      try { parsed = JSON.parse(e.data) } catch { parsed = null }

      if (parsed?.type === 'trace') {
        traces.value.push(parsed)
      } else if (parsed?.type === 'log') {
        _addLog(parsed.text || e.data, _logType(parsed.text || e.data))
      } else {
        _addLog(e.data, _logType(e.data))
      }

      const agentOrder = {
        'OrchestratorAgent': 10,
        'MemoryAgent': 20,
        'ResearchAgent': 35,
        'StrategyAgent': 50,
        'CriticAgent': 65,
        'PlannerAgent': 80,
        'QAAgent': 90,
        'FormatterAgent': 95
      }
      if (parsed?.agent && agentOrder[parsed.agent]) {
        if (parsed.status === 'completed' || parsed.status === 'success') {
          progress.value = agentOrder[parsed.agent]
        } else if (parsed.status === 'started') {
          progress.value = agentOrder[parsed.agent] - 5
        }
      }

      if (parsed?.text?.includes('PLAN_GENERATION_COMPLETE')) {
        setTimeout(() => {
          ws.close()
          _fetchResult(data.job_id)
        }, 500)
      }
      if (e.data.startsWith('[FINAL]')) {
        ws.close()
        _fetchResult(data.job_id)
      }
    }

    ws.onerror = () => {
      _addLog('[WARN] WebSocket error — polling for result...', 'error')
      _fetchResult(data.job_id)
    }

    ws.onclose = () => {
      if (status.value === 'processing') {
        _fetchResult(data.job_id)
      }
    }
  }

  async function _fetchResult(id) {
    try {
      const res  = await fetch(`/api/v1/plan/${id}`)
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()

      if (data.status === 'completed') {
        result.value   = data
        status.value   = 'completed'
        progress.value = 100
        _addLog('PLAN_GENERATION_COMPLETE. Output ready.', 'success')
        // Fetch traces from API so timeline shows all agents
        // even if WebSocket missed some events
        await _fetchTraces(id)
      } else if (data.status === 'failed') {
        error.value  = data.error_message || 'Unknown error'
        status.value = 'failed'
        _addLog(`[FATAL] ${error.value}`, 'error')
      } else {
        setTimeout(() => _fetchResult(id), 1500)
      }
    } catch (e) {
      error.value  = e.message
      status.value = 'failed'
      _addLog(`[ERROR] ${e.message}`, 'error')
    }
  }

  async function _fetchTraces(id) {
    try {
      const res = await fetch(`/api/v1/plan/${id}/traces`)
      if (!res.ok) return
      const apiTraces = await res.json()
      // Convert API trace format to WebSocket trace format
      // so AgentTimeline can read them the same way
      const converted = apiTraces.map(t => ({
        type:       'trace',
        agent:      t.agent_name,
        status:     t.status === 'success' ? 'completed' : t.status,
        latency_ms: t.latency_ms || 0,
        timestamp:  t.start_time,
      }))
      // Merge with existing WS traces — API traces are authoritative
      // Replace entire traces array with API data for accuracy
      traces.value = converted
      progress.value = 100
    } catch {
      // silently ignore — timeline is optional
    }
  }

  function reset() {
    ws?.close()
    status.value   = 'idle'
    jobId.value    = null
    logs.value     = []
    traces.value   = []
    result.value   = null
    error.value    = null
    progress.value = 0
  }

  function clearLogs() {
    logs.value   = []
    traces.value = []
  }

  return {
    status:   readonly(status),
    jobId:    readonly(jobId),
    logs:     readonly(logs),
    traces:   readonly(traces),
    result:   readonly(result),
    error:    readonly(error),
    progress: readonly(progress),
    generate,
    reset,
    clearLogs,
  }
}

export function useHistory() {
  const history = ref([])
  const loading = ref(false)
  const error   = ref(null)

  async function fetchHistory() {
    loading.value = true
    try {
      const res  = await fetch('/api/v1/plan/history')
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      history.value = await res.json()
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  return { history, loading, error, fetchHistory }
}