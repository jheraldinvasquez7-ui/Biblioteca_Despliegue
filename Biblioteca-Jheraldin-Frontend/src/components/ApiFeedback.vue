<script setup>
defineProps({
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' }
})
</script>

<template>
  <p v-if="loading" class="api-feedback" role="status">Cargando información...</p>
  <p v-else-if="error" class="api-feedback api-error" role="alert">{{ error }}</p>
</template>
