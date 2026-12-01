<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Menu, ChevronRight, CalendarDays, LogOut } from 'lucide-vue-next'
import { currentUser, logout } from '../stores/auth'

defineProps({ title: String })
defineEmits(['menu'])

const router = useRouter()
const error = ref('')
const initials = (currentUser.value?.nombre || 'U').split(/\s+/).slice(0, 2).map(part => part[0]).join('').toUpperCase()

async function signOut() {
  error.value = ''
  try {
    await logout()
    await router.push('/')
  } catch (requestError) {
    error.value = requestError.message
    await router.push('/')
  }
}
</script>

<template>
  <header class="admin-topbar">
    <button class="icon-btn admin-menu-toggle" @click="$emit('menu')"><Menu /></button>
    <div class="breadcrumb">Biblioteca <ChevronRight :size="14" /><b>{{ title }}</b></div>
    <div class="topbar-right">
      <span class="today-label"><CalendarDays :size="15" />{{ new Date().toLocaleDateString('es-CO', { day: 'numeric', month: 'long', year: 'numeric' }) }}</span>
      <div class="profile-chip"><span class="avatar">{{ initials }}</span><span><b>{{ currentUser?.nombre }}</b><small>{{ currentUser?.rol }}</small></span></div>
      <button class="icon-btn" title="Cerrar sesión" aria-label="Cerrar sesión" @click="signOut"><LogOut /></button>
    </div>
  </header>
  <p v-if="error" class="api-feedback api-error" role="alert">{{ error }}</p>
</template>