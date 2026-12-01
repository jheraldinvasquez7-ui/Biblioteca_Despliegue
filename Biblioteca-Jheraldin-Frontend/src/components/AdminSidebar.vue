<script setup>
import { BookOpen, LayoutDashboard, BookMarked, Users, ClipboardList, ChartNoAxesCombined, Tags, PenLine, ShieldCheck, X } from 'lucide-vue-next'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { currentUser } from '../stores/auth'

defineProps({ open: Boolean })
const route = useRoute()
const links = computed(() => {
  const items = [
    { to: '/panel', label: 'Resumen general', icon: LayoutDashboard },
    { to: '/panel/libros', label: 'Libros', icon: BookMarked },
    { to: '/panel/autores', label: 'Autores', icon: PenLine },
    { to: '/panel/categorias', label: 'Categorías', icon: Tags },
    { to: '/panel/socios', label: 'Socios', icon: Users },
    { to: '/panel/prestamos', label: 'Préstamos', icon: ClipboardList },
    { to: '/panel/reportes', label: 'Reportes', icon: ChartNoAxesCombined }
  ]
  if (currentUser.value?.rol === 'admin') {
    items.push({ to: '/panel/usuarios', label: 'Usuarios y permisos', icon: ShieldCheck })
  }
  return items
})
</script>
<template>
  <aside class="admin-sidebar" :class="{ show: open }">
    <div class="admin-brand"><span class="brand-mark"><BookOpen /></span><span><b>Biblioteca</b><small>JHERALDIN</small></span><button class="sidebar-close" @click="$emit('close')"><X /></button></div>
    <div class="sidebar-label">MENÚ PRINCIPAL</div>
    <RouterLink v-for="item in links" :key="item.to" :to="item.to" class="side-link" :class="{ selected: route.path === item.to }"><component :is="item.icon" />{{ item.label }}</RouterLink>
    <div class="sidebar-bottom"><div class="help-card"><b>Un espacio para crecer</b><p>Gestiona tu biblioteca con claridad y sencillez.</p></div><RouterLink to="/" class="side-link">Volver al sitio público</RouterLink></div>
  </aside>
</template>