<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { authError, login } from '../../stores/auth'

const router = useRouter()
const route = useRoute()
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    const user = await login(email.value, password.value)
    if (user.rol === 'admin' || user.rol === 'bibliotecario') {
      const redirect = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/') && !route.query.redirect.startsWith('//')
        ? route.query.redirect
        : '/panel'
      await router.push(redirect)
    } else {
      await router.push('/')
    }
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <div class="auth-modal">
      <span class="modal-symbol">📖</span>
      <div class="eyebrow">BIENVENIDA DE NUEVO</div>
      <h2>Inicia sesión</h2>
      <p>Ingresa a tu espacio en la biblioteca.</p>
      <p v-if="authError" class="api-feedback api-error" role="alert">{{ authError }}</p>
      <form @submit.prevent="submit">
        <label>Correo electrónico</label>
        <input v-model="email" type="email" autocomplete="username" placeholder="tu@correo.com" required>
        <label>Contraseña</label>
        <input v-model="password" type="password" autocomplete="current-password" placeholder="Tu contraseña" required>
        <p v-if="error" class="api-feedback api-error" role="alert">{{ error }}</p>
        <button class="btn btn-primary btn-full" :disabled="loading">{{ loading ? 'Ingresando...' : 'Iniciar sesión' }}</button>
      </form>
    </div>
  </main>
</template>
