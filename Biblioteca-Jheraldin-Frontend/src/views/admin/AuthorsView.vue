<script setup>
import { computed, onMounted, ref } from 'vue'
import { Pencil, Plus, Trash2 } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { authors, books, loadAuthors, loadBooks } from '../../stores/library'

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const modal = ref(false)
const editing = ref(null)
const isAdmin = computed(() => currentUser.value?.rol === 'admin')

async function reload() {
  await Promise.all([loadAuthors(), loadBooks()])
}

onMounted(async () => {
  try { await reload() } catch (requestError) { error.value = requestError.message } finally { loading.value = false }
})

function openForm(author = null) {
  editing.value = author
    ? { id: author.id, nombre: author.nombre, nacionalidad: author.nacionalidad || '', anio_naci: author.anio_naci }
    : { nombre: '', nacionalidad: '', anio_naci: null }
  error.value = ''
  modal.value = true
}

async function save() {
  saving.value = true
  error.value = ''
  const { id, ...payload } = editing.value
  if (payload.nacionalidad === '') payload.nacionalidad = null
  if (payload.anio_naci === '' || payload.anio_naci === null) payload.anio_naci = null
  try {
    if (id) await api.patch(`/autores/${id}`, payload)
    else await api.post('/autores', payload)
    await reload()
    modal.value = false
  } catch (requestError) { error.value = requestError.message } finally { saving.value = false }
}

async function remove(author) {
  if (!isAdmin.value || !confirm(`¿Eliminar al autor "${author.nombre}"?`)) return
  error.value = ''
  try { await api.delete(`/autores/${author.id}`); await reload() } catch (requestError) { error.value = requestError.message }
}
</script>

<template>
  <PageHeading title="Autores" description="Consulta y administra los autores registrados y sus libros.">
    <button class="btn btn-primary" @click="openForm()"><Plus :size="17" />Agregar autor</button>
  </PageHeading>
  <ApiFeedback :loading="loading" :error="error" />
  <div v-if="!loading" class="panel-card table-panel"><div class="table-wrap">
    <table><thead><tr><th>NOMBRE</th><th>NACIONALIDAD</th><th>AÑO DE NACIMIENTO</th><th>LIBROS</th><th>ACCIONES</th></tr></thead>
      <tbody>
        <tr v-for="author in authors" :key="author.id"><td><b>{{ author.nombre }}</b></td><td>{{ author.nacionalidad || '—' }}</td><td>{{ author.anio_naci || '—' }}</td><td>{{ books.filter(book => book.autor_id === author.id).length }}</td>
          <td><div class="actions"><button class="icon-btn" title="Editar" @click="openForm(author)"><Pencil /></button><button v-if="isAdmin" class="icon-btn danger" title="Eliminar" @click="remove(author)"><Trash2 /></button></div></td>
        </tr>
        <tr v-if="!authors.length"><td colspan="5">No hay autores registrados.</td></tr>
      </tbody>
    </table>
  </div></div>
  <div v-if="modal" class="modal-backdrop" @click.self="modal = false"><div class="form-modal">
    <button class="modal-close" @click="modal = false">×</button><h2>{{ editing.id ? 'Editar autor' : 'Agregar autor' }}</h2>
    <form class="book-form" @submit.prevent="save">
      <div class="field-wide"><label>Nombre *</label><input v-model="editing.nombre" minlength="2" maxlength="100" required></div>
      <div><label>Nacionalidad</label><input v-model="editing.nacionalidad" maxlength="60"></div>
      <div><label>Año de nacimiento</label><input v-model.number="editing.anio_naci" type="number" min="1000" max="2026"></div>
      <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
      <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false">Cancelar</button><button class="btn btn-primary" :disabled="saving">{{ saving ? 'Guardando...' : 'Guardar' }}</button></div>
    </form>
  </div></div>
</template>
