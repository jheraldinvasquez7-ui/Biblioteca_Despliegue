<script setup>
import { ref } from 'vue'
import { registerMember } from '../../stores/auth'

const nombre = ref('')
const email = ref('')
const telefono = ref('')
const password = ref('')
const confirmarPassword = ref('')
const error = ref('')
const sent = ref(false)
const loading = ref(false)

async function submit() {
  error.value = ''
  sent.value = false
  if (password.value !== confirmarPassword.value) {
    error.value = 'Las contraseñas no coinciden.'
    return
  }

  loading.value = true
  try {
    await registerMember({
      nombre: nombre.value.trim(),
      email: email.value.trim(),
      telefono: telefono.value.trim() || null,
      password: password.value,
      confirmar_password: confirmarPassword.value
    })
    sent.value = true
    nombre.value = ''
    email.value = ''
    telefono.value = ''
    password.value = ''
    confirmarPassword.value = ''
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
      <span class="modal-symbol">✦</span>
      <div class="eyebrow">COMUNIDAD LECTORA</div>
      <h2>Crear una cuenta</h2>
      <p>Regístrate para acceder al catálogo y solicitar préstamos.</p>
      <form @submit.prevent="submit">
        <label>Nombre completo</label>
        <input v-model="nombre" autocomplete="name" minlength="3" maxlength="100" placeholder="Tu nombre" required>
        <label>Correo electrónico</label>
        <input v-model="email" type="email" autocomplete="email" placeholder="tu@correo.com" required>
        <label>Teléfono (opcional)</label>
        <input v-model="telefono" autocomplete="tel" placeholder="Número de contacto">
        <label>Contraseña</label>
        <input v-model="password" type="password" autocomplete="new-password" minlength="8" maxlength="64" placeholder="Mínimo 8 caracteres; mayúscula, minúscula y número" required>
        <label>Confirmar contraseña</label>
        <input v-model="confirmarPassword" type="password" autocomplete="new-password" minlength="8" maxlength="64" placeholder="Repite tu contraseña" required>
        <p v-if="error" class="api-feedback api-error" role="alert">{{ error }}</p>
        <p v-if="sent" class="success-note" role="status">Cuenta creada. Ya puedes iniciar sesión.</p>
        <button class="btn btn-primary btn-full" :disabled="loading">{{ loading ? 'Creando cuenta...' : 'Registrarse' }}</button>
      </form>
    </div>
  </main>
</template>
