/**
 * API client — calls the FastAPI backend.
 * Works both in dev (proxied by Vite) and in production (same origin).
 */
const BASE = window.location.origin

async function request(url, options = {}) {
  const res = await fetch(BASE + url, options)
  if (!res.ok) {
    let detail = `HTTP ${res.status}`
    try { detail = (await res.json()).detail || detail } catch (_) {}
    throw new Error(detail)
  }
  return res.json()
}

/** Reset environment and start a new episode. */
export async function resetEnv(taskName = 'easy_task', seed = null) {
  const p = new URLSearchParams({ task_name: taskName })
  if (seed !== null && seed !== '') p.append('seed', seed)
  return request(`/reset?${p}`)
}

/** Submit one action to the environment. */
export async function stepEnv(actionType, content = '') {
  return request('/step', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action_type: actionType, content }),
  })
}

/** Get current episode state. */
export async function getState() {
  return request('/state')
}

/** List all available tasks. */
export async function getTasks() {
  return request('/tasks')
}

/** Run baseline local AI agent for a full episode. */
export async function runBaseline(taskName = 'easy_task', seed = null) {
  const p = new URLSearchParams({ task_name: taskName })
  if (seed !== null && seed !== '') p.append('seed', seed)
  return request(`/baseline?${p}`)
}

/** Grade the current episode. */
export async function gradeEpisode() {
  return request('/grader', { method: 'POST' })
}

/** Check local AI API health. */
export async function checkAIHealth() {
  return request('/ai/health')
}
