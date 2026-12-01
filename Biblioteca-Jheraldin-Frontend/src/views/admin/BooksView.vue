<script setup>
import { computed, onMounted, ref } from 'vue'
import { Search, Plus, Pencil, Trash2, Upload, CloudUpload } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { currentUser } from '../../stores/auth'
import { books, authors, categories, loadBooks, loadAuthors, loadCategories } from '../../stores/library'

const query = ref('')
const modal = ref(false)
const editing = ref(null)
const coverFile = ref(null)
const showNewAuthor = ref(false)
const newAuthor = ref({ nombre: '', nacionalidad: '', anio_naci: '' })
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const coverImporting = ref(false)
const coverImportProgress = ref('')
const coverImportMessage = ref('')
const isAdmin = computed(() => currentUser.value?.rol === 'admin')
const pendingCloudinaryCovers = computed(() => books.value.filter(book =>
  book.portada_url?.startsWith('https://covers.openlibrary.org/')
))
const filtered = computed(() => books.value.filter(book =>
  `${book.titulo} ${book.autor?.nombre || ''}`.toLowerCase().includes(query.value.toLowerCase())
))

async function reload() {
  await Promise.all([loadBooks(), loadAuthors(), loadCategories()])
}

onMounted(async () => {
  try {
    await reload()
    if (isAdmin.value && pendingCloudinaryCovers.value.length) {
      await importAllCoversToCloudinary()
    }
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})

function fresh() {
  clearCover()
  showNewAuthor.value = false
  newAuthor.value = { nombre: '', nacionalidad: '', anio_naci: '' }
  editing.value = {
    titulo: '',
    descripcion: '',
    isbn: '',
    anio_publicacion: new Date().getFullYear(),
    ejemplares: 1,
    autor_id: authors.value[0]?.id || '',
    categoria_ids: categories.value.slice(0, 1).map(item => item.id)
  }
  error.value = ''
  modal.value = true
}

function edit(book) {
  clearCover()
  showNewAuthor.value = false
  editing.value = {
    id: book.id,
    titulo: book.titulo,
    descripcion: book.descripcion || '',
    isbn: book.isbn,
    anio_publicacion: book.anio_publicacion,
    ejemplares: book.ejemplares,
    autor_id: book.autor_id,
    categoria_ids: book.categorias.map(item => item.id)
  }
  error.value = ''
  modal.value = true
}

function changeAuthor(event) {
  showNewAuthor.value = event.target.value === 'otro'
  if (showNewAuthor.value) {
    editing.value.autor_id = ''
    newAuthor.value = { nombre: '', nacionalidad: '', anio_naci: '' }
  }
}

function clearCover() {
  if (coverFile.value?.previewUrl) URL.revokeObjectURL(coverFile.value.previewUrl)
  coverFile.value = null
}

function chooseCover(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return

  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    error.value = 'La portada debe ser JPG, PNG o WebP.'
    return
  }
  if (file.size > 5 * 1024 * 1024) {
    error.value = 'La portada no puede superar 5 MB.'
    return
  }

  clearCover()
  coverFile.value = { file, previewUrl: URL.createObjectURL(file) }
  error.value = ''
}

async function save() {
  saving.value = true
  error.value = ''
  try {
    if (categories.value.length === 0) {
      throw new Error('Primero registra al menos una categoría en la sección Categorías.')
    }
    if (editing.value.categoria_ids.length === 0) {
      throw new Error('Selecciona al menos una categoría para el libro.')
    }

    if (showNewAuthor.value) {
      if (!newAuthor.value.nombre.trim()) {
        throw new Error('Escribe el nombre del autor nuevo.')
      }
      const authorPayload = {
        nombre: newAuthor.value.nombre.trim(),
        nacionalidad: newAuthor.value.nacionalidad.trim() || null,
        anio_naci: newAuthor.value.anio_naci ? Number(newAuthor.value.anio_naci) : null
      }
      const createdAuthor = await api.post('/autores', authorPayload)
      authors.value.push(createdAuthor)
      editing.value.autor_id = createdAuthor.id
      showNewAuthor.value = false
      newAuthor.value = { nombre: '', nacionalidad: '', anio_naci: '' }
    }

    if (!editing.value.autor_id) {
      throw new Error('Selecciona un autor o agrega uno nuevo.')
    }

    const { id } = editing.value
    const payload = {
      titulo: editing.value.titulo,
      descripcion: editing.value.descripcion.trim() || null,
      isbn: editing.value.isbn,
      anio_publicacion: Number(editing.value.anio_publicacion),
      ejemplares: Number(editing.value.ejemplares),
      autor_id: Number(editing.value.autor_id),
      categoria_ids: editing.value.categoria_ids.map(Number)
    }
    let bookId = id
    if (bookId) {
      await api.patch(`/libros/${bookId}`, payload)
    } else {
      const createdBook = await api.post('/libros/', payload)
      bookId = createdBook.id
      editing.value.id = bookId
    }

    if (coverFile.value) {
      try {
        await api.upload(`/libros/${bookId}/portada`, coverFile.value.file)
      } catch (uploadError) {
        await loadBooks()
        error.value = `El libro quedó guardado, pero no se pudo subir la portada: ${uploadError.message}`
        return
      }
      clearCover()
    }
    await loadBooks()
    modal.value = false
  } catch (requestError) {
    if (editing.value.id) {
      try {
        await loadBooks()
      } catch (reloadError) {
        error.value = `${requestError.message} Además, no se pudo actualizar la lista: ${reloadError.message}`
        return
      }
    }
    error.value = requestError.message
  } finally {
    saving.value = false
  }
}

async function remove(book) {
  if (!isAdmin.value || !confirm(`¿Eliminar "${book.titulo}"?`)) return
  error.value = ''
  try {
    await api.delete(`/libros/${book.id}`)
    await loadBooks()
  } catch (requestError) {
    error.value = requestError.message
  }
}

async function uploadCover(event, book) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return
  error.value = ''
  try {
    await api.upload(`/libros/${book.id}/portada`, file)
    await loadBooks()
  } catch (requestError) {
    error.value = requestError.message
  }
}

async function importAllCoversToCloudinary() {
  if (!isAdmin.value || coverImporting.value || pendingCloudinaryCovers.value.length === 0) return
  const pending = [...pendingCloudinaryCovers.value]

  coverImporting.value = true
  coverImportMessage.value = ''
  error.value = ''
  let uploaded = 0
  const failures = []

  coverImportProgress.value = `Importando automáticamente ${pending.length} portadas a Cloudinary...`
  for (let index = 0; index < pending.length; index += 1) {
    const book = pending[index]
    coverImportProgress.value = `Subiendo ${index + 1} de ${pending.length}: ${book.titulo}`
    try {
      await api.post(`/libros/${book.id}/portada/cloudinary`, {})
      uploaded += 1
    } catch (requestError) {
      const message = requestError.status === 404
        ? 'la ruta de importación aún no está disponible en el backend desplegado'
        : requestError.message
      failures.push(`${book.titulo}: ${message}`)
      if ([401, 403, 404, 503].includes(requestError.status)) break
    }
  }

  try {
    await loadBooks()
  } catch (requestError) {
    error.value = `Se procesaron ${uploaded} portadas, pero no se pudo actualizar la lista: ${requestError.message}`
  }

  coverImportProgress.value = ''
  coverImportMessage.value = failures.length
    ? `Se subieron ${uploaded} de ${pending.length} portadas. Fallaron: ${failures.join(' · ')}`
    : `Listo: ${uploaded} portadas quedaron guardadas en Cloudinary.`
  coverImporting.value = false
}
</script>

<template>
  <PageHeading title="Gestión de libros" description="Administra los títulos y ejemplares del catálogo.">
    <span
      v-if="isAdmin && pendingCloudinaryCovers.length"
      class="btn btn-outline cloudinary-import-button"
      role="status"
    >
      <CloudUpload :size="17" />
      {{ coverImporting ? `Subiendo portadas (${pendingCloudinaryCovers.length})...` : `${pendingCloudinaryCovers.length} portadas pendientes de Cloudinary` }}
    </span>
    <button class="btn btn-primary" @click="fresh"><Plus :size="17" />Agregar libro</button>
  </PageHeading>
  <ApiFeedback :loading="loading" :error="error" />
  <p v-if="coverImportProgress" class="api-feedback" role="status">{{ coverImportProgress }}</p>
  <p v-if="coverImportMessage" class="api-feedback" :class="{ 'api-error': coverImportMessage.includes('Fallaron:') }" role="status">{{ coverImportMessage }}</p>
  <template v-if="!loading">
    <div class="toolbar-row">
      <div class="search-box compact"><Search /><input v-model="query" placeholder="Buscar libro o autor..."></div>
      <span class="muted-count">{{ books.length }} registros</span>
    </div>
    <div class="panel-card table-panel"><div class="table-wrap">
      <table><thead><tr><th>LIBRO</th><th>AUTOR</th><th>AÑO</th><th>EJEMPLARES</th><th>DISPONIBLES</th><th>ACCIONES</th></tr></thead>
        <tbody>
          <tr v-for="book in filtered" :key="book.id">
            <td><div class="book-cell"><img :src="book.portada_url || 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=100'" :alt="book.titulo"><b>{{ book.titulo }}</b></div><p v-if="book.descripcion" class="book-description-preview">{{ book.descripcion }}</p></td>
            <td>{{ book.autor?.nombre || '—' }}</td><td>{{ book.anio_publicacion }}</td><td>{{ book.ejemplares }}</td><td>{{ book.disponibles }}</td>
            <td><div class="actions">
              <button class="icon-btn" title="Editar" @click="edit(book)"><Pencil /></button>
              <label class="icon-btn file-action" title="Subir portada"><Upload /><input type="file" accept="image/jpeg,image/png,image/webp" @change="uploadCover($event, book)"></label>
              <button v-if="isAdmin" class="icon-btn danger" title="Eliminar" @click="remove(book)"><Trash2 /></button>
            </div></td>
          </tr>
          <tr v-if="!filtered.length"><td colspan="6">No hay libros que coincidan con la búsqueda.</td></tr>
        </tbody>
      </table>
    </div></div>
  </template>

  <div v-if="modal" class="modal-backdrop" @click.self="modal = false; clearCover()">
    <div class="form-modal">
      <button class="modal-close" @click="modal = false; clearCover()">×</button>
      <div class="eyebrow">CATÁLOGO BIBLIOGRÁFICO</div><h2>{{ editing.id ? 'Editar libro' : 'Agregar libro' }}</h2>
      <p>Los cambios se guardarán en la base de datos.</p>
      <form class="book-form" @submit.prevent="save">
        <div class="field-wide"><label>Título *</label><input v-model="editing.titulo" maxlength="150" required></div>
        <div class="field-wide"><label>Descripción</label><textarea v-model="editing.descripcion" maxlength="2000" rows="3" placeholder="Resumen breve para ayudar a los lectores a elegir este libro."></textarea></div>
        <div><label>ISBN (13 dígitos) *</label><input v-model="editing.isbn" minlength="13" maxlength="13" pattern="[0-9]{13}" required></div>
        <div><label>Año de publicación *</label><input v-model.number="editing.anio_publicacion" type="number" min="1450" max="2026" required></div>
        <div><label>Ejemplares *</label><input v-model.number="editing.ejemplares" type="number" min="1" max="50" required></div>
        <div class="field-wide author-picker">
          <label>Autor *</label>
          <select v-model="editing.autor_id" required @change="changeAuthor">
            <option disabled value="">Selecciona un autor</option>
            <option v-for="author in authors" :key="author.id" :value="author.id">{{ author.nombre }}</option>
            <option value="otro">Otro (agregar nuevo autor)</option>
          </select>
        </div>
        <div v-if="showNewAuthor" class="field-wide nested-form">
          <label>Nombre del autor *</label><input v-model="newAuthor.nombre" minlength="2" maxlength="100" :required="showNewAuthor">
          <label>Nacionalidad</label><input v-model="newAuthor.nacionalidad" maxlength="60">
          <label>Año de nacimiento</label><input v-model="newAuthor.anio_naci" type="number" min="1000" max="2026">
          <small>El autor se guardará primero y luego quedará seleccionado para este libro.</small>
        </div>
        <fieldset class="field-wide category-picker">
          <legend>Categorías *</legend>
          <p v-if="categories.length">Elige una o varias categorías ya registradas.</p>
          <div v-if="categories.length" class="category-options">
            <label v-for="category in categories" :key="category.id">
              <input v-model="editing.categoria_ids" type="checkbox" :value="category.id" :disabled="editing.categoria_ids.length >= 5 && !editing.categoria_ids.includes(category.id)">
              {{ category.nombre }}
            </label>
          </div>
          <p v-else>No hay categorías registradas. <RouterLink class="text-link inline-action" to="/panel/categorias" @click="modal = false; clearCover()">Agregar categorías</RouterLink> antes de crear el libro.</p>
        </fieldset>
        <div class="field-wide cover-picker">
          <label>Portada del libro</label>
          <input type="file" accept="image/jpeg,image/png,image/webp" @change="chooseCover">
          <small>JPG, PNG o WebP, máximo 5 MB. Se subirá a Cloudinary al guardar el libro.</small>
          <div v-if="coverFile" class="cover-preview">
            <img :src="coverFile.previewUrl" alt="Vista previa de portada seleccionada">
            <span>{{ coverFile.file.name }}</span>
          </div>
        </div>
        <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
        <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false; clearCover()">Cancelar</button><button class="btn btn-primary" :disabled="saving || !categories.length">{{ saving ? 'Guardando...' : coverFile && editing.id ? 'Guardar y reintentar portada' : 'Guardar libro' }}</button></div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.toolbar-row {
  gap: 16px;
}

.muted-count {
  color: #647168;
  font-size: 15px;
}

.book-description-preview {
  max-width: 460px;
  margin: 5px 0 0;
  color: #68776c;
  font-size: 13px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}

:deep(.page-heading h1) {
  font-size: clamp(29px, 2.8vw, 36px);
}

:deep(.page-heading p) {
  font-size: 16px;
  line-height: 1.55;
}

:deep(.page-heading .eyebrow) {
  font-size: 11px;
}

:deep(.page-heading > .btn) {
  min-height: 48px;
  font-size: 15px;
}

:deep(.search-box.compact) {
  min-height: 48px;
}

:deep(.search-box.compact input) {
  font-size: 15px;
}

:deep(.table-panel table) {
  min-width: 860px;
}

:deep(.table-panel th) {
  padding: 15px 14px;
  font-size: 12px;
  letter-spacing: 0.8px;
}

:deep(.table-panel td) {
  padding: 14px;
  font-size: 15px;
  line-height: 1.5;
}

:deep(.book-cell img) {
  width: 48px;
  height: 62px;
}

:deep(.book-cell b) {
  font-size: 15px;
  line-height: 1.4;
}

:deep(.table-panel .icon-btn) {
  width: 40px;
  height: 40px;
}

:deep(.form-modal h2) {
  font-size: 30px;
}

:deep(.form-modal > p) {
  font-size: 15px;
  line-height: 1.55;
}

:deep(.book-form label) {
  font-size: 14px;
}

:deep(.book-form input),
:deep(.book-form select),
:deep(.book-form textarea) {
  font-size: 15px;
}

:deep(.book-form input),
:deep(.book-form select) {
  height: 48px;
}

:deep(.book-form textarea) {
  min-height: 96px;
  line-height: 1.5;
}

:deep(.nested-form small),
:deep(.cover-picker small),
:deep(.category-picker > p) {
  font-size: 13px;
  line-height: 1.55;
}

:deep(.category-options label) {
  font-size: 14px;
}

:deep(.modal-actions .btn) {
  min-height: 44px;
  font-size: 15px;
}

@media (max-width: 650px) {
  :deep(.page-heading) {
    align-items: flex-start;
  }

  :deep(.page-heading h1) {
    font-size: 29px;
  }
}

.cloudinary-import-button {
  min-height: 48px;
  white-space: nowrap;
}

@media (max-width: 900px) {
  :deep(.page-heading) {
    flex-wrap: wrap;
    gap: 12px;
  }

  .cloudinary-import-button {
    white-space: normal;
  }
}
</style>
