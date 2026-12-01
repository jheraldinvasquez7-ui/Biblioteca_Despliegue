<script setup>
import { computed } from 'vue'
import SiteHeader from '../components/SiteHeader.vue'
import SiteFooter from '../components/SiteFooter.vue'
import { currentUser } from '../stores/auth'

const showFooter = computed(() => currentUser.value?.rol !== 'socio')
</script>
<template><SiteHeader /><RouterView /><SiteFooter v-if="showFooter" /></template>