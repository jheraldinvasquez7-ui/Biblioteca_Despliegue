<script setup>
import { onMounted, ref } from 'vue'
import { ArrowRight, BookOpen, CalendarDays, CheckCircle2, Clock3, TriangleAlert } from 'lucide-vue-next'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { getAll } from '../../stores/library'
import { money } from '../../utils/format'

const loans = ref([])
const fines = ref(null)
const loading = ref(true)
const error = ref('')
const today = new Date().toISOString().slice(0, 10)
const activeLoans = ref([])
const returnedLoans = ref([])
const overdueLoans = ref([])
const memberName = currentUser.value?.nombre?.split(' ')[0] || 'Lector'

onMounted(async () => {
  try {
    const [memberLoans, memberFines] = await Promise.all([
      getAll('/socios/me/prestamos'),
      api.get('/socios/me/multas')
    ])
    loans.value = memberLoans.sort((left, right) => right.fecha_prestamo.localeCompare(left.fecha_prestamo))
    activeLoans.value = loans.value.filter(loan => !loan.fecha_devolucion && loan.fecha_limite >= today)
    overdueLoans.value = loans.value.filter(loan => !loan.fecha_devolucion && loan.fecha_limite < today)
    returnedLoans.value = loans.value.filter(loan => loan.fecha_devolucion)
    fines.value = memberFines
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})

function loanStatus(loan) {
  if (loan.fecha_devolucion) return { text: 'Devuelto', className: 'returned' }
  if (loan.fecha_limite < today) return { text: 'Atrasado', className: 'overdue' }
  return { text: 'En lectura', className: 'reading' }
}

function formatDate(value) {
  return new Intl.DateTimeFormat('es-CO', { day: 'numeric', month: 'long', year: 'numeric' })
    .format(new Date(`${value}T00:00:00`))
}
</script>

<template>
  <main class="member-dashboard">
    <section class="member-welcome">
      <div class="member-welcome-copy">
        <span class="eyebrow">TU ESPACIO DE LECTURA</span>
        <h1>Hola, {{ memberName }}<br><em>¿Qué estás leyendo?</em></h1>
        <p>Aquí encuentras tus préstamos, tus devoluciones y nuevas historias para descubrir.</p>
        <RouterLink class="btn btn-primary member-browse-button" to="/catalogo">Explorar catálogo <ArrowRight :size="17" /></RouterLink>
      </div>
      <div class="member-welcome-art"><BookOpen :size="100" stroke-width="1" /><span>Una historia<br>te espera</span></div>
    </section>

    <ApiFeedback :loading="loading" :error="error" />
    <template v-if="!loading && !error">
      <section class="member-stats" aria-label="Resumen de lectura">
        <article class="member-stat"><span class="member-stat-icon reading"><BookOpen :size="20" /></span><div><strong>{{ activeLoans.length }}</strong><span>En lectura</span></div></article>
        <article class="member-stat"><span class="member-stat-icon overdue"><TriangleAlert :size="20" /></span><div><strong>{{ overdueLoans.length }}</strong><span>Por devolver</span></div></article>
        <article class="member-stat"><span class="member-stat-icon returned"><CheckCircle2 :size="20" /></span><div><strong>{{ returnedLoans.length }}</strong><span>Devoluciones</span></div></article>
        <article class="member-stat"><span class="member-stat-icon fine"><CalendarDays :size="20" /></span><div><strong>{{ fines?.items?.length ? money(fines.total_adeudado) : 'Al día' }}</strong><span>{{ fines?.items?.length ? 'Saldo pendiente' : 'Sin saldo pendiente' }}</span></div></article>
      </section>

      <section class="member-section">
        <div class="member-section-heading">
          <div><span class="eyebrow">SIGUE CON TU HISTORIA</span><h2>Mis libros</h2><p>Los libros que tienes actualmente en préstamo.</p></div>
          <RouterLink class="text-link" to="/catalogo">Ver catálogo <ArrowRight :size="16" /></RouterLink>
        </div>
        <div v-if="activeLoans.length || overdueLoans.length" class="member-book-grid">
          <article v-for="loan in [...overdueLoans, ...activeLoans]" :key="loan.id" class="member-book-card">
            <div class="member-book-cover">
              <img v-if="loan.libro?.portada_url" :src="loan.libro.portada_url" :alt="`Portada de ${loan.libro.titulo}`">
              <BookOpen v-else :size="42" stroke-width="1.2" />
              <span class="member-loan-status" :class="loanStatus(loan).className">{{ loanStatus(loan).text }}</span>
            </div>
            <div class="member-book-info">
              <span class="member-book-category">{{ loan.libro?.categorias?.[0]?.nombre || 'LECTURA' }}</span>
              <h3>{{ loan.libro?.titulo || `Libro ${loan.libro_id}` }}</h3>
              <p>{{ loan.libro?.autor?.nombre || 'Autor no disponible' }}</p>
              <div class="member-due-date"><Clock3 :size="15" /><span>{{ loan.fecha_devolucion ? 'Devuelto' : 'Devolver antes del' }} <b>{{ formatDate(loan.fecha_devolucion || loan.fecha_limite) }}</b></span></div>
            </div>
          </article>
        </div>
        <div v-else class="member-empty">
          <span><BookOpen :size="26" /></span><div><h3>Aún no tienes libros en préstamo</h3><p>Explora el catálogo y encuentra tu próxima lectura.</p></div>
          <RouterLink class="btn btn-outline btn-small" to="/catalogo">Explorar libros</RouterLink>
        </div>
      </section>

      <section class="member-section member-history-section">
        <div class="member-section-heading">
          <div><span class="eyebrow">TU CAMINO LECTOR</span><h2>Libros que ya devolviste</h2><p>El historial de tus préstamos devueltos.</p></div>
        </div>
        <div v-if="returnedLoans.length" class="member-history-list">
          <article v-for="loan in returnedLoans" :key="loan.id" class="member-history-row">
            <div class="history-book-icon"><img v-if="loan.libro?.portada_url" :src="loan.libro.portada_url" :alt="`Portada de ${loan.libro.titulo}`"><BookOpen v-else :size="20" /></div>
            <div class="history-book-title"><h3>{{ loan.libro?.titulo || `Libro ${loan.libro_id}` }}</h3><p>{{ loan.libro?.autor?.nombre || 'Autor no disponible' }}</p></div>
            <span class="history-loan-date">Préstamo {{ formatDate(loan.fecha_prestamo) }}</span>
            <span class="history-returned"><CheckCircle2 :size="16" /> Devuelto {{ formatDate(loan.fecha_devolucion) }}</span>
          </article>
        </div>
        <div v-else class="member-empty member-empty-compact">
          <span><CheckCircle2 :size="24" /></span><div><h3>Tu historial empezará aquí</h3><p>Cuando devuelvas un libro, aparecerá en esta lista.</p></div>
        </div>
      </section>

      <section class="member-fines" :class="{ 'has-fines': fines?.items?.length }">
        <div class="member-fines-icon"><CheckCircle2 v-if="!fines?.items?.length" :size="22" /><TriangleAlert v-else :size="22" /></div>
        <div><h2>{{ fines?.items?.length ? 'Multas pendientes' : 'Todo al día' }}</h2><p>{{ fines?.items?.length ? `${fines.items.length} préstamo(s) con saldo pendiente` : 'No tienes multas pendientes. ¡Gracias por cuidar tus lecturas!' }}</p></div>
        <strong v-if="fines?.items?.length">{{ money(fines.total_adeudado) }}</strong>
      </section>
    </template>
  </main>
</template>
