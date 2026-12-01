<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Search, SlidersHorizontal, ArrowRight } from 'lucide-vue-next'
import BookCard from '../../components/BookCard.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { books, categories, loadBooks, loadCategories } from '../../stores/library'

const router = useRouter()
const q = ref('')
const category = ref('Todas')
const loading = ref(true)
const borrowingId = ref(null)
const error = ref('')
const message = ref('')
const selectedBook = ref(null)
const selectedDays = ref(14)
const loanModal = ref(false)
const activeLoanBookIds = ref(new Set())
const isMember = computed(() => currentUser.value?.rol === 'socio')
const categoryNames = computed(() => ['Todas', ...categories.value.map(item => item.nombre)])
const estimatedDueDate = computed(() => {
  const dueDate = new Date()
  dueDate.setDate(dueDate.getDate() + Number(selectedDays.value))
  return dueDate.toLocaleDateString('es-CO', { dateStyle: 'long' })
})
const filtered = computed(() => books.value.filter(book =>
  (book.titulo + ' ' + (book.autor?.nombre || '') + ' ' + book.categorias.map(item => item.nombre).join(' '))
    .toLowerCase().includes(q.value.toLowerCase()) &&
  (category.value === 'Todas' || book.categorias.some(item => item.nombre === category.value))
))

async function loadMemberLoans() {
  if (!isMember.value) return
  const memberLoans = await api.get('/socios/me/prestamos?skip=0&limit=100')
  activeLoanBookIds.value = new Set(
    memberLoans.items
      .filter(loan => !loan.fecha_devolucion)
      .map(loan => loan.libro_id)
  )
}

onMounted(async () => {
  try {
    await Promise.all([loadBooks(), loadCategories(), loadMemberLoans()])
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})

function startBorrow(book) {
  if (!isMember.value) {
    router.push({ name: 'acceso', query: { redirect: '/catalogo' } })
    return
  }
  if (!book.disponibles || activeLoanBookIds.value.has(book.id)) return

  selectedBook.value = book
  selectedDays.value = 14
  error.value = ''
  loanModal.value = true
}

async function borrowBook() {
  const book = selectedBook.value
  if (!book) return

  borrowingId.value = book.id
  error.value = ''
  message.value = ''
  try {
    const loan = await api.post('/socios/me/prestamos', {
      libro_id: book.id,
      dias: Number(selectedDays.value)
    })
    activeLoanBookIds.value = new Set([...activeLoanBookIds.value, book.id])
    message.value = `¡Préstamo registrado! Devuelve "${book.titulo}" antes del ${loan.fecha_limite}.`
    loanModal.value = false
    selectedBook.value = null
    await loadBooks()
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    borrowingId.value = null
  }
}
</script>

<template>
  <main>
    <section class="catalog-hero">
      <div class="eyebrow">NUESTRO CATÁLOGO</div>
      <h1>Encuentra tu próxima<br><em>gran lectura.</em></h1>
      <p>Explora los títulos disponibles en nuestra biblioteca.</p>
    </section>
    <section class="section catalog-section">
      <div class="catalog-toolbar">
        <div class="search-box"><Search :size="18" /><input v-model="q" placeholder="Buscar por título, autor o categoría..."></div>
        <div class="filter-select"><SlidersHorizontal :size="16" /><select v-model="category"><option v-for="item in categoryNames" :key="item">{{ item }}</option></select></div>
      </div>
      <ApiFeedback :loading="loading" :error="error" />
      <p v-if="message" class="api-feedback borrow-success" role="status">{{ message }} <RouterLink to="/mis-libros">Ver mis libros <ArrowRight :size="14" /></RouterLink></p>
      <template v-if="!loading">
        <div class="catalog-count">{{ filtered.length }} títulos encontrados</div>
        <div class="book-grid catalog-grid">
          <BookCard v-for="book in filtered" :key="book.id" :book="book">
            <template #actions="{ book: selectedBook }">
              <button
                v-if="isMember"
                class="btn btn-primary catalog-borrow-button"
                :disabled="!selectedBook.disponibles || activeLoanBookIds.has(selectedBook.id) || borrowingId === selectedBook.id"
                @click="startBorrow(selectedBook)"
              >
                {{ activeLoanBookIds.has(selectedBook.id) ? 'Ya está en Mis libros' : selectedBook.disponibles ? 'Prestar este libro' : 'No disponible' }}
              </button>
              <RouterLink v-else-if="!currentUser" class="catalog-login-link" :to="{ name: 'acceso', query: { redirect: '/catalogo' } }">
                Inicia sesión para prestar
              </RouterLink>
            </template>
          </BookCard>
        </div>
        <div v-if="!filtered.length" class="empty-state"><h3>No encontramos resultados</h3><p>Prueba con otro título, autor o categoría.</p></div>
      </template>
    </section>
    <div v-if="loanModal && selectedBook" class="modal-backdrop" @click.self="!borrowingId && (loanModal = false)">
      <section class="form-modal" role="dialog" aria-modal="true" aria-labelledby="loan-modal-title">
        <button class="modal-close" type="button" aria-label="Cerrar" :disabled="Boolean(borrowingId)" @click="loanModal = false">×</button>
        <h2 id="loan-modal-title">Confirmar préstamo</h2>
        <p>Vas a solicitar <strong>{{ selectedBook.titulo }}</strong>.</p>
        <form class="book-form" @submit.prevent="borrowBook">
          <div class="field-wide">
            <label for="loan-days">Duración del préstamo</label>
            <select id="loan-days" v-model.number="selectedDays">
              <option :value="7">7 días</option>
              <option :value="14">14 días</option>
              <option :value="21">21 días</option>
              <option :value="30">30 días</option>
            </select>
          </div>
          <p class="field-wide">Fecha estimada de devolución: <strong>{{ estimatedDueDate }}</strong></p>
          <div class="field-wide modal-actions">
            <button type="button" class="btn btn-outline" :disabled="Boolean(borrowingId)" @click="loanModal = false">Cancelar</button>
            <button class="btn btn-primary" :disabled="Boolean(borrowingId)">
              {{ borrowingId ? 'Registrando...' : 'Confirmar préstamo' }}
            </button>
          </div>
        </form>
      </section>
    </div>
  </main>
</template>
