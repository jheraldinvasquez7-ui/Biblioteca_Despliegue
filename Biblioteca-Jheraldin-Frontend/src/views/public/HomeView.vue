<script setup>
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, BookOpen } from 'lucide-vue-next'
import BookCard from '../../components/BookCard.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { books, loadBooks } from '../../stores/library'

const loading = ref(true)
const error = ref('')
const featuredBooks = computed(() => [...books.value]
  .sort((first, second) => second.disponibles - first.disponibles)
  .slice(0, 4))

onMounted(async () => {
  try {
    await loadBooks()
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="home-page">
    <section class="home-welcome">
      <div class="home-welcome-copy">
        <div class="eyebrow"><span />BIBLIOTECA JHERALDIN</div>
        <h1>Encuentra tu<br><em>próxima lectura.</em></h1>
        <p>Explora libros para aprender, imaginar y disfrutar a tu propio ritmo.</p>
        <RouterLink class="btn btn-primary btn-large" to="/catalogo">
          Explorar catálogo <ArrowRight :size="17" />
        </RouterLink>
      </div>
      <div class="home-welcome-art" aria-hidden="true">
        <BookOpen :size="72" :stroke-width="1" />
      </div>
    </section>

    <section class="section home-books">
      <div class="section-heading">
        <div>
          <div class="eyebrow">DESCUBRE ALGO NUEVO</div>
          <h2>Libros para <em>explorar.</em></h2>
        </div>
        <RouterLink class="text-link" to="/catalogo">
          Ver todo el catálogo <ArrowRight :size="16" />
        </RouterLink>
      </div>

      <ApiFeedback :loading="loading" :error="error" />
      <div v-if="!loading && !error && featuredBooks.length" class="book-grid">
        <BookCard v-for="book in featuredBooks" :key="book.id" :book="book" />
      </div>
      <div v-else-if="!loading && !error" class="home-empty">
        <BookOpen :size="28" :stroke-width="1.5" />
        <p>Pronto encontrarás aquí libros para descubrir.</p>
        <RouterLink class="text-link" to="/catalogo">
          Explorar catálogo <ArrowRight :size="16" />
        </RouterLink>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home-page {
  min-height: calc(100vh - 82px);
}

.home-welcome {
  position: relative;
  overflow: hidden;
  min-height: 340px;
  padding: 58px max(10%, calc((100% - 1120px) / 2));
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 40px;
  background:
    radial-gradient(ellipse at 86% 20%, #ffffff80 0, transparent 29%),
    linear-gradient(115deg, #f2efe6 0%, #f2efe6 62%, #e9e7dc 100%);
}

.home-welcome-copy {
  position: relative;
  z-index: 1;
  max-width: 550px;
}

.home-welcome h1 {
  margin: 20px 0 12px;
  color: var(--green);
  font: 500 clamp(40px, 5vw, 58px)/1.08 var(--serif);
  letter-spacing: -1px;
}

.home-welcome h1 em,
.home-books h2 em {
  color: #9a8050;
  font-weight: 500;
}

.home-welcome-copy > p {
  max-width: 410px;
  margin-bottom: 23px;
  color: #6f7b72;
  font-size: 14px;
  line-height: 1.8;
}

.home-welcome-art {
  position: relative;
  width: 188px;
  height: 188px;
  flex: 0 0 188px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: linear-gradient(145deg, #f8f6ef, #ded9ca);
  color: #8d7447;
  box-shadow: 0 18px 42px #183c3214, inset 0 0 0 1px #ffffffb0;
}

.home-welcome-art::before,
.home-welcome-art::after {
  position: absolute;
  content: "";
  border: 1px solid #b89a624d;
  border-radius: 50%;
}

.home-welcome-art::before {
  inset: -14px;
}

.home-welcome-art::after {
  inset: 14px;
}

.home-books {
  padding-top: 56px;
  padding-bottom: 68px;
}

.home-books .section-heading {
  margin-bottom: 27px;
}

.home-books h2 {
  margin-top: 10px;
  color: var(--green);
  font: 500 34px/1.2 var(--serif);
}

.home-empty {
  min-height: 170px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  border: 1px solid #e9e7df;
  background: #fffefa;
  color: #9a8050;
  text-align: center;
}

.home-empty p {
  margin: 0;
  color: #6f7b72;
  font-size: 13px;
}

.home-books :deep(.book-card) {
  border: 1px solid #ece9df;
  border-radius: 7px;
  background: #fffefa;
  box-shadow: 0 5px 16px #183c3208;
  transition: transform 160ms ease, box-shadow 160ms ease;
}

.home-books :deep(.book-card:hover) {
  transform: translateY(-4px);
  box-shadow: 0 12px 26px #183c3214;
}

.home-books :deep(.book-info) {
  padding: 16px 14px 18px;
}

@media (max-width: 700px) {
  .home-welcome {
    min-height: 0;
    padding: 54px 7%;
  }

  .home-welcome-art {
    display: none;
  }

  .home-books {
    padding: 46px 7% 55px;
  }

  .home-books .section-heading {
    align-items: flex-start;
    gap: 14px;
  }

  .home-books h2 {
    font-size: 29px;
  }
}

@media (max-width: 460px) {
  .home-books .section-heading {
    flex-direction: column;
  }
}

@media (prefers-reduced-motion: reduce) {
  .home-books :deep(.book-card) {
    transition: none;
  }

  .home-books :deep(.book-card:hover) {
    transform: none;
  }
}
</style>
