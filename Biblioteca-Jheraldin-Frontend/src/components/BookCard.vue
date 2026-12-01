<script setup>
defineProps({ book: { type: Object, required: true } })
</script>
<template>
  <article class="book-card">
    <div class="book-cover">
      <img :src="book.portada_url || 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=500'" :alt="book.titulo">
      <span class="availability" :class="{ unavailable: book.disponibles === 0 }">{{ book.disponibles > 0 ? `${book.disponibles} disponibles` : 'No disponible' }}</span>
    </div>
    <div class="book-info">
      <small>{{ book.categorias?.[0]?.nombre || 'Sin categoría' }} · {{ book.anio_publicacion }}</small>
      <h3>{{ book.titulo }}</h3>
      <p>{{ book.autor?.nombre || 'Autor no especificado' }}</p>
      <p v-if="book.descripcion" class="book-description">{{ book.descripcion }}</p>
      <span class="isbn">ISBN {{ book.isbn }}</span>
      <slot name="actions" :book="book" />
    </div>
  </article>
</template>