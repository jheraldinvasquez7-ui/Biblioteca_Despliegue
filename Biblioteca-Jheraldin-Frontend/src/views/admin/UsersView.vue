<script setup>
import { onMounted, ref } from 'vue'
import { Plus } from 'lucide-vue-next'
import PageHeading from '../../components/PageHeading.vue'
import ApiFeedback from '../../components/ApiFeedback.vue'
import { api } from '../../services/api'
import { getAll } from '../../stores/library'

const users = ref([])
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const modal = ref(false)
const form = ref({ nombre: '', email: '', password: '', rol: 'bibliotecario' })

async function reload() {
  users.value = await getAll('/usuarios')
}

onMounted(async () => {
  try { await reload() } catch (requestError) { error.value = requestError.message } finally { loading.value = false }
})

function openForm() {
  form.value = { nombre: '', email: '', password: '', rol: 'bibliotecario' }
  error.value = ''
  modal.value = true
}

async function createUser() {
  saving.value = true
  error.value = ''
  try {
    await api.post('/usuarios', form.value)
    await reload()
    modal.value = false
  } catch (requestError) { error.value = requestError.message } finally { saving.value = false }
}

async function updateRole(user, event) {
  const rol = event.target.value
  error.value = ''
  try { await api.patch(`/usuarios/${user.id}/rol`, { rol }); await reload() } catch (requestError) { error.value = requestError.message }
}

async function updateActive(user, event) {
  const activo = event.target.value === 'true'
  error.value = ''
  try { await api.patch(`/usuarios/${user.id}/activo`, { activo }); await reload() } catch (requestError) { error.value = requestError.message }
}
</script>

<template>
  <PageHeading title="Usuarios y permisos" description="Administra las cuentas y los roles del sistema.">
    <button class="btn btn-primary" @click="openForm"><Plus :size="17" />Crear usuario</button>
  </PageHeading>
  <div class="info-callout">La administración de usuarios está restringida al rol administrador.</div>
  <ApiFeedback :loading="loading" :error="error" />
  <div v-if="!loading" class="panel-card table-panel"><div class="table-wrap">
    <table><thead><tr><th>USUARIO</th><th>CORREO</th><th>ROL</th><th>ESTADO</th></tr></thead>
      <tbody><tr v-for="user in users" :key="user.id">
        <td><b>{{ user.nombre }}</b></td><td>{{ user.email }}</td>
        <td><select :value="user.rol" @change="updateRole(user, $event)"><option value="admin">Admin</option><option value="bibliotecario">Bibliotecario</option><option value="socio">Socio</option></select></td>
        <td><select :value="String(user.activo)" @change="updateActive(user, $event)"><option value="true">Activo</option><option value="false">Inactivo</option></select></td>
      </tr><tr v-if="!users.length"><td colspan="4">No hay usuarios registrados.</td></tr></tbody>
    </table>
  </div></div>
  <div v-if="modal" class="modal-backdrop" @click.self="modal = false"><div class="form-modal">
    <button class="modal-close" @click="modal = false">×</button><h2>Crear usuario</h2>
    <form class="book-form" @submit.prevent="createUser">
      <div class="field-wide"><label>Nombre *</label><input v-model="form.nombre" minlength="3" maxlength="100" required></div>
      <div class="field-wide"><label>Correo electrónico *</label><input v-model="form.email" type="email" required></div>
      <div class="field-wide"><label>Contraseña *</label><input v-model="form.password" type="password" minlength="8" maxlength="64" required><small>Debe contener mayúscula, minúscula y número.</small></div>
      <div class="field-wide"><label>Rol *</label><select v-model="form.rol"><option value="bibliotecario">Bibliotecario</option><option value="admin">Administrador</option><option value="socio">Socio</option></select></div>
      <p v-if="error" class="api-feedback api-error field-wide" role="alert">{{ error }}</p>
      <div class="field-wide modal-actions"><button type="button" class="btn btn-outline" @click="modal = false">Cancelar</button><button class="btn btn-primary" :disabled="saving">{{ saving ? 'Creando...' : 'Crear usuario' }}</button></div>
    </form>
  </div></div>
</template>
