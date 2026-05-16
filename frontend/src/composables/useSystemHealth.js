import { ref } from 'vue'

export function useSystemHealth() {
  const health  = ref(null)
  const loading = ref(false)

  async function fetchHealth() {
    loading.value = true
    try {
      const res = await fetch('/api/v1/plan/system-health')
      health.value = await res.json()
    } catch {
      health.value = { api: 'unreachable', database: 'unknown', redis: 'unknown', celery_workers: 0, total_jobs: 0, completed_jobs: 0 }
    } finally {
      loading.value = false
    }
  }

  return { health, loading, fetchHealth }
}