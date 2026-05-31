const API_BASE = '/api'

export async function sendMessage(message, sessionId, chatHistory = []) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      session_id: sessionId,
      chat_history: chatHistory,
    }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Server error ${res.status}`)
  }
  return res.json()
}

export async function fetchHistory(sessionId) {
  const res = await fetch(`${API_BASE}/history/${sessionId}`)
  if (!res.ok) throw new Error(`Server error ${res.status}`)
  return res.json()
}

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`)
  if (!res.ok) throw new Error('Backend unreachable')
  return res.json()
}
