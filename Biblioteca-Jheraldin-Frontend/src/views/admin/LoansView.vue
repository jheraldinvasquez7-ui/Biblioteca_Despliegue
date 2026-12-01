<script setup>
import { computed, onMounted, ref } from 'vue'
import { Plus } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import StatusPill from '../../components/StatusPill.vue'
import { api } from '../../services/api'
import { books, loadBooks, getAll } from '../../stores/library'
import { money } from '../../utils/format'

const loans = ref([])
const members = ref([])
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const modal = ref(false)
const form = ref({ libro_id: '', socio_id: '', dias: 14 })
const today = new Date().toISOString().slice(0, 10)
const activeLoans = computed(() => loans.value.filter(loan => !loan.fecha_devolucion && loan.fecha_limite >= today).length)
const overdueLoans = computed(() => loans.value.filter(loan => !loan.fecha_devolucion && loan.fecha_limite < today).length)
const returnedLoans = computed(() => loans.value.filter(loan => loan.fecha_devolucion).length)

async function reload() {
  const [loanItems, memberItems] = await Promise.all([
    getAll('/prestamos'),
    getAll('/socios'),
    loadBooks()
  ])
  loans.value = loanItems
  members.value = memberItems
}

onMounted(async () => {
  try { await reload() } catch (requestError) { error.value = requestError.message } finally { loading.value = false }
})

function openForm() {
  form.value = { libro_id: books.value[0]?.id || '', socio_id: members.value[0]?.id || '', dias: 14 }
  error.value = ''
  modal.value = true
}

async function createLoan() {
  saving.value = true
  error.value = ''
  try {
    await api.post('/prestamos', {
      libro_id: Number(form.value.libro_id),
      socio_id: Number(form.value.socio_id),
      dias: Number(form.value.dias)
    })
    await reload()
    modal.value = false
  } catch (requestError) { error.value = requestError.message } finally { saving.value = false }
}

async function returnLoan(loan) {
  error.value = ''
  try { await api.post(`/prestamos/${loan.id}/devolucion`, {}); await reload() } catch (requestError) { error.value = requestError.message }
}

async function payFine(loan) {
  error.value = ''
  try { await api.post(`/prestamos/${loan.id}/pago-multa`); await reload() } catch (requestError) { error.value = requestError.message }
}

function status(loan) {
  if (loan.fecha_devolucion) return 'Devuelto'
  return loan.fecha_limite < today ? 'Vencido' : 'Activo'
}
</script>

<template>
  <PageHeading title="Préstamos" description="Consulta y gestiona préstamos, devoluciones y multas.">
    <button class="btn btn-primary" @click="openForm"><Plus :size="17" />Registrar préstamo</button>
  </PageHeading>
  <ApiFeedback :loading="loading" :error="error" />
  <template v-if="!loading">
    <div class="stat-grid mini-stats">
      <div class="stat-card"><span>Activos</span><strong>{{ activeLoans }}</strong></div>
      <div class="stat-card"><span>Vencidos</span><strong>{{ overdueLoans }}</strong></div>
      <div class="stat-card"><span>Devueltos</span><strong>{{ returnedLoans }}</strong></div>
    </div>
    <div class="panel-card table-panel"><div class="table-wrap">
      <table><thead><tr><th>N.º</th><th>LIBRO</th><th>SOCIO</th><th>FECHA PRÉSTAMO</th><th>FECHA LÍMITE</th><th>ESTADO</th><th>MULTA</th><th>ACCIONES</th></tr></thead>
        <tbody>
          <tr v-for="loan in loans" :key="loan.id">
            <td>#{{ loan.id }}</td><td><b>{{ loan.libro?.titulo || `Libro ${loan.libro_id}` }}</b></td><td>{{ loan.socio?.nombre || `Socio ${loan.socio_id}` }}</td>
            <td>{{ loan.fecha_prestamo }}</td><td>{{ loan.fecha_limite }}</td><td><StatusPill :label="status(loan)" /></td><td>{{ money(loan.multa) }}<small v-if="loan.multa > 0">{{ loan.multa_pagada ? ' Pagada' : ' Pendiente' }}</small></td>
            <td><div class="actions"><button v-if="!loan.fecha_devolucion" class="btn btn-outline btn-small" @click="returnLoan(loan)">Registrar devolución</button><button v-if="loan.multa > 0 && !loan.multa_pagada" class="btn btn-outline btn-small" @click="payFine(loan)">Pagar multa</button></div></td>
          </tr>
          <tr v-if="!loans.length"><td colspan="8">No hay préstamos registrados.</td></tr>
        </tbody>
      </table>
    </div></div>
  </template>
  <div v-if="modal" class="modal-backdrop" @click.self="modal = false"><div class="form-modal">
    <button class="modal-close" @click="modal = false">×</button><h2>Registrar préstamo</h2>
    <form class="book-form" @submit.prevent="createLoan">
      <div class="field-wide"><label>Libro *</label><select v-model="form.libro_id" required><option v-for="book in books.filter(item => item.disponibles > 0)" :key="book.id" :value="book.id">{{ book.titulo }} ({{ book.disponibles }} disponibles)</option></select></div>
      <div class="field-wide"><label>Socio *</label><select v-model="form.socio_id" required><option v-for="member in members.filter(item => item.activo)" :key="member.id" :value="member.id">{{ member.nombre }} — {{ member.email }}</option></select></div>
      <div><label>Duración (días)</label><input v-model.number="form.dias" type="number" min="1" max="30" required></div>
      <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
      <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false">Cancelar</button><button class="btn btn-primary" :disabled="saving">{{ saving ? 'Guardando...' : 'Crear préstamo' }}</button></div>
    </form>
  </div></div>
</template>
