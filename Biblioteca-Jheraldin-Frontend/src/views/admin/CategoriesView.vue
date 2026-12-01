<script setup>
import { computed, onMounted, ref } from 'vue'
import { Tags, Pencil, Plus, Trash2 } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { books, categories, loadBooks, loadCategories } from '../../stores/library'

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const modal = ref(false)
const editing = ref(null)
const isAdmin = computed(() => currentUser.value?.rol === 'admin')

async function reload() {
  await Promise.all([loadCategories(), loadBooks()])
}

onMounted(async () => {
  try { await reload() } catch (requestError) { error.value = requestError.message } finally { loading.value = false }
})

function openForm(category = null) {
  editing.value = category
    ? { id: category.id, nombre: category.nombre, descripcion: category.descripcion || '' }
    : { nombre: '', descripcion: '' }
  error.value = ''
  modal.value = true
}

async function save() {
  saving.value = true
  error.value = ''
  const { id, ...payload } = editing.value
  if (!payload.descripcion.trim()) payload.descripcion = null
  try {
    if (id) await api.patch(`/categorias/${id}`, payload)
    else await api.post('/categorias', payload)
    await reload()
    modal.value = false
  } catch (requestError) { error.value = requestError.message } finally { saving.value = false }
}

async function remove(category) {
  if (!isAdmin.value || !confirm(`¿Eliminar la categoría "${category.nombre}"?`)) return
  error.value = ''
  try { await api.delete(`/categorias/${category.id}`); await reload() } catch (requestError) { error.value = requestError.message }
}
</script>

<template>
  <PageHeading title="Categorías" description="Organiza los libros por temas y géneros.">
    <button class="btn btn-primary" @click="openForm()"><Plus :size="17" />Agregar categoría</button>
  </PageHeading>
  <ApiFeedback :loading="loading" :error="error" />
  <div v-if="!loading" class="category-grid">
    <article class="category-card" v-for="category in categories" :key="category.id">
      <span class="category-icon"><Tags :size="21" /></span>
      <small class="category-label">CATEGORÍA</small>
      <h3>{{ category.nombre }}</h3>
      <p>{{ category.descripcion || 'Sin descripción' }}</p>
      <div class="category-count">{{ books.filter(book => book.categorias.some(item => item.id === category.id)).length }} libros asociados</div>
      <div class="actions"><button class="icon-btn" title="Editar" @click="openForm(category)"><Pencil /></button><button v-if="isAdmin" class="icon-btn danger" title="Eliminar" @click="remove(category)"><Trash2 /></button></div>
    </article>
    <div v-if="!categories.length" class="category-empty">
      <Tags :size="26" />
      <p>No hay categorías registradas todavía.</p>
      <button class="btn btn-primary" @click="openForm()">Crear la primera categoría</button>
    </div>
  </div>
  <div v-if="modal" class="modal-backdrop" @click.self="modal = false"><div class="form-modal">
    <button class="modal-close" @click="modal = false">×</button><h2>{{ editing.id ? 'Editar categoría' : 'Agregar categoría' }}</h2>
    <form class="book-form" @submit.prevent="save">
      <div class="field-wide"><label>Nombre *</label><input v-model="editing.nombre" minlength="3" maxlength="50" required></div>
      <div class="field-wide"><label>Descripción</label><textarea v-model="editing.descripcion" maxlength="200" rows="3"></textarea></div>
      <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
      <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false">Cancelar</button><button class="btn btn-primary" :disabled="saving">{{ saving ? 'Guardando...' : 'Guardar' }}</button></div>
    </form>
  </div></div>
</template>

<style scoped>
.category-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: 18px;
}

.category-card {
  position: relative;
  min-width: 0;
  padding: 22px;
  overflow: hidden;
  border: 1px solid #e8e5da;
  border-radius: 8px;
  background: linear-gradient(145deg, #fffefa 0%, #f5f3eb 100%);
  box-shadow: 0 5px 16px #183c320a;
  transition: transform 160ms ease, box-shadow 160ms ease;
}

.category-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 24px #183c3214;
}

.category-icon {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  margin-bottom: 15px;
  border-radius: 50%;
  background: #e8eee8;
  color: #315b45;
}

.category-label {
  color: #9a8050;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.4px;
}

.category-card h3 {
  margin: 8px 0;
  color: var(--green);
  font: 600 21px/1.3 var(--serif);
  overflow-wrap: anywhere;
}

.category-card p {
  min-height: 42px;
  margin-bottom: 12px;
  color: #68776c;
  font-size: 14px;
  line-height: 1.55;
}

.category-count {
  color: #52675b;
  font-size: 13px;
  font-weight: 600;
}

.category-card .actions {
  display: flex;
  justify-content: flex-end;
  gap: 6px;
  margin-top: 12px;
}

.category-empty {
  grid-column: 1 / -1;
  display: grid;
  justify-items: center;
  gap: 12px;
  padding: 34px 18px;
  border: 1px dashed #c9c4b3;
  border-radius: 8px;
  background: #f5f3eb;
  color: #9a8050;
  text-align: center;
}

.category-empty p {
  margin: 0;
  color: #52675b;
  font-size: 15px;
}

@media (prefers-reduced-motion: reduce) {
  .category-card {
    transition: none;
  }

  .category-card:hover {
    transform: none;
  }
}
</style>
