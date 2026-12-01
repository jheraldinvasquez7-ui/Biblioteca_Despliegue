<script setup>
import { onMounted, ref } from 'vue'
import { BookOpen, Users, ClipboardList, CircleAlert, TrendingUp, ArrowRight, BookMarked } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import StatusPill from '../../components/StatusPill.vue'
import { api } from '../../services/api'

const summary = ref(null)
const recentLoans = ref([])
const loading = ref(true)
const error = ref('')
const today = new Date().toISOString().slice(0, 10)

const stats = [
  { label: 'Total de libros', key: 'total_libros', sub: 'En el catálogo', icon: BookOpen, kind: 'green' },
  { label: 'Socios activos', key: 'total_socios_activos', sub: 'Comunidad lectora', icon: Users, kind: 'gold' },
  { label: 'Préstamos activos', key: 'total_prestados', sub: 'En circulación', icon: ClipboardList, kind: 'blue' },
  { label: 'Préstamos vencidos', key: 'total_vencidos', sub: 'Requieren seguimiento', icon: CircleAlert, kind: 'rose' }
]

onMounted(async () => {
  try {
    const [report, page] = await Promise.all([
      api.get('/reportes/resumen'),
      api.get('/prestamos?skip=0&limit=5')
    ])
    summary.value = report
    recentLoans.value = page.items
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})

function status(loan) {
  if (loan.fecha_devolucion) return 'Devuelto'
  return loan.fecha_limite < today ? 'Vencido' : 'Activo'
}
</script>

<template>
  <PageHeading title="Resumen general" description="Administra la información y las actividades de la biblioteca." />
  <div class="welcome-banner"><div><span>BIENVENIDA A TU ESPACIO DE TRABAJO</span><h2>Una biblioteca organizada,<br><em>historias que siguen creciendo.</em></h2><p>Este es el resumen de la actividad de tu biblioteca.</p></div><BookOpen class="banner-art" :size="90" /></div>
  <ApiFeedback :loading="loading" :error="error" />
  <template v-if="summary">
    <div class="stat-grid">
      <div v-for="stat in stats" :key="stat.key" class="stat-card">
        <div class="stat-icon" :class="stat.kind"><component :is="stat.icon" /></div><span>{{ stat.label }}</span><strong>{{ summary[stat.key] }}</strong><small><TrendingUp :size="13" />{{ stat.sub }}</small>
      </div>
    </div>
    <div class="dashboard-grid">
      <div class="panel-card"><div class="panel-heading"><div><h3>Préstamos recientes</h3><p>Actividad registrada en la biblioteca</p></div><RouterLink class="text-link" to="/panel/prestamos">Ver todos <ArrowRight :size="14" /></RouterLink></div>
        <div class="table-wrap"><table><thead><tr><th>LIBRO</th><th>SOCIO</th><th>FECHA LÍMITE</th><th>ESTADO</th></tr></thead>
          <tbody><tr v-for="loan in recentLoans" :key="loan.id"><td><b>{{ loan.libro?.titulo || `Libro ${loan.libro_id}` }}</b></td><td>{{ loan.socio?.nombre || `Socio ${loan.socio_id}` }}</td><td>{{ loan.fecha_limite }}</td><td><StatusPill :label="status(loan)" /></td></tr><tr v-if="!recentLoans.length"><td colspan="4">No hay préstamos registrados.</td></tr></tbody>
        </table></div>
      </div>
      <div class="panel-card quick-panel"><div class="panel-heading"><div><h3>Accesos rápidos</h3><p>Atajos para tus tareas frecuentes</p></div></div>
        <RouterLink to="/panel/libros"><BookMarked /><span><b>Gestionar libros</b><small>Organiza el catálogo</small></span><ArrowRight /></RouterLink>
        <RouterLink to="/panel/socios"><Users /><span><b>Ver socios</b><small>Administra la comunidad</small></span><ArrowRight /></RouterLink>
        <RouterLink to="/panel/prestamos"><ClipboardList /><span><b>Consultar préstamos</b><small>Controla la circulación</small></span><ArrowRight /></RouterLink>
      </div>
    </div>
  </template>
</template>
