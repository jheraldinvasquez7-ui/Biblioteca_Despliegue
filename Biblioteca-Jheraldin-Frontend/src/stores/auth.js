import { ref } from 'vue'
import { api, clearTokens, saveTokens } from '../services/api'

export const currentUser = ref(null)
export const authReady = ref(false)
export const authError = ref('')

let initialization

export async function initializeAuth() {
  if (initialization) return initialization
  initialization = (async () => {
    const accessToken = localStorage.getItem('biblioteca_access_token')
    if (accessToken) {
      try {
        currentUser.value = await api.get('/auth/me')
      } catch (error) {
        if (error.status === 401 || error.status === 403) clearTokens()
        currentUser.value = null
        if (error.status !== 401 && error.status !== 403) {
          authError.value = `No se pudo validar la sesión: ${error.message}`
        }
      }
    }
    authReady.value = true
  })()
  return initialization
}

export async function login(email, password) {
  authError.value = ''
  const tokens = await api.login(email, password)
  saveTokens(tokens)
  try {
    currentUser.value = await api.get('/auth/me')
    return currentUser.value
  } catch (error) {
    clearTokens()
    currentUser.value = null
    throw error
  }
}

export async function registerMember(details) {
  return api.post('/auth/registro', details)
}

export async function logout() {
  try {
    await api.logout()
  } finally {
    clearTokens()
    currentUser.value = null
  }
}
