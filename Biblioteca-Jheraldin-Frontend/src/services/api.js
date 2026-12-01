const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/+$/, '')
const TOKEN_KEY = 'biblioteca_access_token'
const REFRESH_KEY = 'biblioteca_refresh_token'
let refreshRequest

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export function saveTokens(tokens) {
  localStorage.setItem(TOKEN_KEY, tokens.access_token)
  localStorage.setItem(REFRESH_KEY, tokens.refresh_token)
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH_KEY)
}

function refreshAccessToken() {
  if (refreshRequest) return refreshRequest
  refreshRequest = performTokenRefresh().finally(() => {
    refreshRequest = null
  })
  return refreshRequest
}

async function performTokenRefresh() {
  const refreshToken = getRefreshToken()
  if (!refreshToken) return false

  const response = await fetch(`${API_URL}/auth/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken })
  })

  if (!response.ok) {
    const contentType = response.headers.get('content-type') || ''
    const payload = contentType.includes('application/json') ? await response.json() : null
    if (response.status === 401 || response.status === 403) {
      clearTokens()
      return false
    }
    throw new ApiError(responseMessage(payload, response.status), response.status)
  }

  saveTokens(await response.json())
  return true
}

function responseMessage(payload, status) {
  if (typeof payload?.detail === 'string') return payload.detail
  if (Array.isArray(payload?.detail)) {
    return payload.detail.map(error => error.msg).filter(Boolean).join('. ')
  }
  return `La solicitud falló (${status}).`
}

async function send(path, options = {}, retry = true) {
  const headers = new Headers(options.headers || {})
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  if (response.status === 401 && retry && getRefreshToken() && await refreshAccessToken()) {
    return send(path, options, false)
  }

  if (response.status === 204) return null

  const contentType = response.headers.get('content-type') || ''
  const payload = contentType.includes('application/json')
    ? await response.json()
    : await response.text()

  if (!response.ok) {
    throw new ApiError(responseMessage(payload, response.status), response.status)
  }
  return payload
}

function jsonOptions(method, body) {
  return {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  }
}

export const api = {
  get: path => send(path),
  post: (path, body) => send(path, jsonOptions('POST', body)),
  patch: (path, body) => send(path, jsonOptions('PATCH', body)),
  delete: path => send(path, { method: 'DELETE' }),
  upload: (path, file) => {
    const body = new FormData()
    body.append('archivo', file)
    return send(path, { method: 'PUT', body })
  },
  logout: async () => {
    await refreshAccessToken()
    const refreshToken = getRefreshToken()
    if (!refreshToken) return null
    return send('/auth/logout', jsonOptions('POST', { refresh_token: refreshToken }), false)
  },
  login: (email, password) => {
    const body = new URLSearchParams({ username: email, password })
    return send('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body
    }, false)
  },
  getApiUrl: () => API_URL
}
