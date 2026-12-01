<script setup>
import { onMounted, ref } from 'vue'
import { BookMarked, Clock3, CircleAlert, Tags, PenLine } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'

const reports = [
  { key: 'libros-mas-prestados', title: 'Libros más prestados', desc: 'Títulos con mayor movimiento', icon: BookMarked, columns: [['titulo_libro', 'Libro'], ['nombre_autor', 'Autor'], ['total_prestamos', 'Préstamos']] },
  { key: 'prestamos-vencidos', title: 'Préstamos vencidos', desc: 'Préstamos que superaron su fecha límite', icon: Clock3, columns: [['prestamo_id', 'Préstamo'], ['titulo_libro', 'Libro'], ['nombre_socio', 'Socio'], ['fecha_limite', 'Fecha límite'], ['dias_retraso', 'Días de retraso']] },
  { key: 'socios-con-multas', title: 'Socios con multas', desc: 'Saldos pendientes de los socios', icon: CircleAlert, columns: [['nombre_socio', 'Socio'], ['email_socio', 'Correo'], ['total_multas', 'Total multas'], ['prestamos_con_multa', 'Préstamos con multa']] },
  { key: 'categorias', title: 'Reporte por categorías', desc: 'Distribución de libros por categoría', icon: Tags, columns: [['nombre_categoria', 'Categoría'], ['total_libros', 'Libros']] },
  { key: 'autores', title: 'Reporte de autores', desc: 'Libros, ejemplares y préstamos por autor', icon: PenLine, columns: [['nombre_autor', 'Autor'], ['total_libros', 'Libros'], ['total_ejemplares', 'Ejemplares'], ['total_prestamos', 'Préstamos']] }
]

const activeReport = ref(reports[0])
const rows = ref([])
const loading = ref(true)
const error = ref('')

async function loadReport(report) {
  activeReport.value = report
  loading.value = true
  error.value = ''
  try {
    const query = report.key === 'libros-mas-prestados' ? '?limite=100' : '?skip=0&limit=100'
    const page = await api.get(`/reportes/${report.key}${query}`)
    rows.value = page.items
  } catch (requestError) {
    rows.value = []
    error.value = requestError.message
  } finally {
    loading.value = false
  }
}

onMounted(() => loadReport(activeReport.value))
</script>

<template>
  <PageHeading title="Reportes" description="Consulta indicadores y reportes de la actividad bibliotecaria." />
  <div class="report-grid">
    <button v-for="report in reports" :key="report.key" class="report-card report-button" :class="{ 'report-selected': activeReport.key === report.key }" @click="loadReport(report)">
      <span class="report-icon"><component :is="report.icon" /></span><span><b>{{ report.title }}</b><small>{{ report.desc }}</small></span>
    </button>
  </div>
  <section class="panel-card table-panel report-results">
    <div class="panel-heading"><div><h3>{{ activeReport.title }}</h3><p>{{ activeReport.desc }}</p></div></div>
    <ApiFeedback :loading="loading" :error="error" />
    <div v-if="!loading && !error" class="table-wrap"><table>
      <thead><tr><th v-for="column in activeReport.columns" :key="column[0]">{{ column[1] }}</th></tr></thead>
      <tbody><tr v-for="(row, index) in rows" :key="index"><td v-for="column in activeReport.columns" :key="column[0]">{{ row[column[0]] ?? '—' }}</td></tr><tr v-if="!rows.length"><td :colspan="activeReport.columns.length">No hay datos para este reporte.</td></tr></tbody>
    </table></div>
  </section>
</template>
