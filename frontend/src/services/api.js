
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001'
).replace(/\/$/, '')

export async function apiRequest(endpoint, options = {}) {
  const isFormData = options.body instanceof FormData

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
      ...options.headers,
    },
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.detail || `API Error: ${response.status}`)
  }

  if (data.success === false) {
    throw new Error(data.message || 'API request failed')
  }

  return data
}

export function getApiBaseUrl() {
  return API_BASE_URL
}

export function getWebSocketUrl(path) {
  const url = new URL(API_BASE_URL)
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  url.pathname = path
  return url.toString()
}

export default API_BASE_URL
