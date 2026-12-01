<script setup>
import { computed, onMounted, ref } from 'vue'
import { Pencil, Plus, Trash2 } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { getAll } from '../../stores/library'

const members = ref([])
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const modal = ref(false)
const editing = ref(null)
const isAdmin = computed(() => currentUser.value?.rol === 'admin')

async function reload() {
  members.value = await getAll('/socios')
}

onMounted(async () => {
  try { await reload() } catch (requestError) { error.value = requestError.message } finally { loading.value = false }
})

function openForm(member = null) {
  editing.value = member
    ? { id: member.id, nombre: member.nombre, email: member.email, telefono: member.telefono || '', activo: member.activo }
    : { nombre: '', email: '', telefono: '', activo: true }
  error.value = ''
  modal.value = true
}

async function save() {
  saving.value = true
  error.value = ''
  const { id, ...payload } = editing.value
  payload.telefono = payload.telefono.trim() || null
  try {
    if (id) await api.patch(`/socios/${id}`, payload)
    else await api.post('/socios', payload)
    await reload()
    modal.value = false
  } catch (requestError) { error.value = requestError.message } finally { saving.value = false }
}

async function remove(member) {
  if (!isAdmin.value || !confirm(`¿Eliminar a "${member.nombre}"?`)) return
  error.value = ''
  try { await api.delete(`/socios/${member.id}`); await reload() } catch (requestError) { error.value = requestError.message }
}
</script>

<template>
  <PageHeading title="Socios" description="Consulta y administra la información de los socios.">
    <button class="btn btn-primary" @click="openForm()"><Plus :size="17" />Agregar socio</button>
  </PageHeading>
  <ApiFeedback :loading="loading" :error="error" />
  <div v-if="!loading" class="panel-card table-panel"><div class="table-wrap">
    <table><thead><tr><th>SOCIO</th><th>CORREO ELECTRÓNICO</th><th>TELÉFONO</th><th>ESTADO</th><th>ACCIONES</th></tr></thead>
      <tbody>
        <tr v-for="member in members" :key="member.id"><td><b>{{ member.nombre }}</b></td><td>{{ member.email }}</td><td>{{ member.telefono || '—' }}</td>
          <td><span class="status" :class="member.activo ? 'activo' : 'inactivo'">{{ member.activo ? 'Activo' : 'Inactivo' }}</span></td>
          <td><div class="actions"><button class="icon-btn" title="Editar" @click="openForm(member)"><Pencil /></button><button v-if="isAdmin" class="icon-btn danger" title="Eliminar" @click="remove(member)"><Trash2 /></button></div></td>
        </tr>
        <tr v-if="!members.length"><td colspan="5">No hay socios registrados.</td></tr>
      </tbody>
    </table>
  </div></div>
  <div v-if="modal" class="modal-backdrop" @click.self="modal = false"><div class="form-modal">
    <button class="modal-close" @click="modal = false">×</button><h2>{{ editing.id ? 'Editar socio' : 'Agregar socio' }}</h2>
    <form class="book-form" @submit.prevent="save">
      <div class="field-wide"><label>Nombre *</label><input v-model="editing.nombre" minlength="2" maxlength="100" required></div>
      <div class="field-wide"><label>Correo electrónico *</label><input v-model="editing.email" type="email" required></div>
      <div><label>Teléfono</label><input v-model="editing.telefono" pattern="[0-9 +]{7,15}"></div>
      <div v-if="editing.id"><label>Estado</label><select v-model="editing.activo"><option :value="true">Activo</option><option :value="false">Inactivo</option></select></div>
      <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
      <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false">Cancelar</button><button class="btn btn-primary" :disabled="saving">{{ saving ? 'Guardando...' : 'Guardar' }}</button></div>
    </form>
  </div></div>
</template>
