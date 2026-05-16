import { ref, onMounted, onUnmounted } from 'vue'

export function useHealth() {
  const healthy = ref(null) // null = checking, true = ok, false = down

  async function check() {
    try {
      const res = await fetch('/health')
      healthy.value = res.ok
    } catch {
      healthy.value = false
    }
  }

  let timer
  onMounted(() => {
    check()
    timer = setInterval(check, 30000)
  })
  onUnmounted(() => clearInterval(timer))

  return { healthy }
}
