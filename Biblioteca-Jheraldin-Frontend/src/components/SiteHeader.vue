<script setup>
import { BookOpen, ArrowRight, Menu, X } from 'lucide-vue-next'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { currentUser, logout } from '../stores/auth'

const open = ref(false)
const router = useRouter()
const logoutError = ref('')

async function signOut() {
  logoutError.value = ''
  try {
    await logout()
    await router.push('/')
  } catch (error) {
    logoutError.value = error.message
    await router.push('/')
  }
}
</script>

<template>
  <header class="site-header">
    <RouterLink class="brand" :to="currentUser?.rol === 'socio' ? '/catalogo' : '/'"><span class="brand-mark"><BookOpen :size="23" /></span><span><strong>Biblioteca</strong><small>JHERALDIN</small></span></RouterLink>
    <nav class="main-nav" :class="{ open }">
      <template v-if="currentUser?.rol === 'socio'">
        <RouterLink to="/catalogo">Catálogo</RouterLink>
        <RouterLink to="/mis-libros">Mis libros</RouterLink>
      </template>
      <template v-else>
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/catalogo">Catálogo</RouterLink>
      </template>
    </nav>
    <div class="header-actions">
      <template v-if="currentUser">
        <RouterLink v-if="['admin', 'bibliotecario'].includes(currentUser.rol)" class="btn btn-outline btn-small" to="/panel">Panel</RouterLink>
        <span class="signed-in-name">{{ currentUser.nombre }}</span>
        <button class="btn btn-primary btn-small" @click="signOut">Cerrar sesión</button>
      </template>
      <template v-else>
        <RouterLink class="btn btn-outline btn-small" to="/acceso">Iniciar sesión</RouterLink>
        <RouterLink class="btn btn-primary btn-small" to="/inscripcion">Registrarse <ArrowRight :size="15" /></RouterLink>
      </template>
    </div>
    <button class="icon-btn mobile-toggle" @click="open = !open"><Menu v-if="!open" /><X v-else /></button>
  </header>
  <p v-if="logoutError" class="api-feedback api-error" role="alert">{{ logoutError }}</p>
</template>