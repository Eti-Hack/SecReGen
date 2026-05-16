const BASE = '/api'

async function request(method, path, body, isFormData = false) {
  const opts = { method, headers: {} }
  if (body) {
    if (isFormData) {
      opts.body = body
    } else {
      opts.headers['Content-Type'] = 'application/json'
      opts.body = JSON.stringify(body)
    }
  }
  const res = await fetch(`${BASE}${path}`, opts)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail ?? res.statusText)
  }
  return res.json()
}

export const api = {
  analyzeApk: (file) => {
    const form = new FormData()
    form.append('file', file)
    return request('POST', '/analyze', form, true)
  },
  generateTests: (sessionId, findingIds) =>
    request('POST', '/generate-tests', { session_id: sessionId, finding_ids: findingIds }),
  downloadUrl: (sessionId) => `${BASE}/download/${sessionId}`,
  getSession: (sessionId) => request('GET', `/session/${sessionId}`),
  deleteSession: (sessionId) => request('DELETE', `/session/${sessionId}`),
  llmInfo: () => request('GET', '/llm/info'),
}
