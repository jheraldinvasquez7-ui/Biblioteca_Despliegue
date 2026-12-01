import { createRouter, createWebHistory } from 'vue-router'
import PublicLayout from '../layouts/PublicLayout.vue'
import AdminLayout from '../layouts/AdminLayout.vue'
import { currentUser, initializeAuth } from '../stores/auth'
const routes = [
 { path:'/', component:PublicLayout, children:[
  {path:'',name:'inicio',component:()=>import('../views/public/HomeView.vue')},
  {path:'catalogo',name:'catalogo',component:()=>import('../views/public/CatalogView.vue')},
  {path:'nosotros',redirect:{name:'inicio'}},
  {path:'acceso',name:'acceso',component:()=>import('../views/public/LoginView.vue')},
  {path:'inscripcion',name:'inscripcion',component:()=>import('../views/public/RegisterView.vue')},
  {path:'mis-libros',name:'mis-libros',component:()=>import('../views/public/AccountView.vue'),meta:{requiresMember:true}}
 ]},
 {path:'/panel',component:AdminLayout,meta:{requiresStaff:true},children:[
  {path:'',name:'panel',component:()=>import('../views/admin/DashboardView.vue')},
  {path:'libros',name:'libros',component:()=>import('../views/admin/BooksView.vue')},
  {path:'autores',name:'autores',component:()=>import('../views/admin/AuthorsView.vue')},
  {path:'categorias',name:'categorias',component:()=>import('../views/admin/CategoriesView.vue')},
  {path:'socios',name:'socios',component:()=>import('../views/admin/MembersView.vue')},
  {path:'prestamos',name:'prestamos',component:()=>import('../views/admin/LoansView.vue')},
  {path:'reportes',name:'reportes',component:()=>import('../views/admin/ReportsView.vue')},
  {path:'usuarios',name:'usuarios',component:()=>import('../views/admin/UsersView.vue'),meta:{requiresAdmin:true}}
 ] }
 ]
 const router = createRouter({history:createWebHistory(),routes,scrollBehavior(){return {top:0}}})

 router.beforeEach(async to => {
 await initializeAuth()
  if (currentUser.value?.rol === 'socio' && !['catalogo', 'mis-libros'].includes(to.name)) {
    return { name: 'catalogo' }
  }
  if (to.matched.some(record => record.meta.requiresMember)) {
   if (!currentUser.value) return { name: 'acceso', query: { redirect: to.fullPath } }
   if (currentUser.value.rol !== 'socio') {
     return { name: ['admin', 'bibliotecario'].includes(currentUser.value.rol) ? 'panel' : 'inicio' }
   }
 }
 if (to.matched.some(record => record.meta.requiresAuth) && !currentUser.value) {
   return { name: 'acceso', query: { redirect: to.fullPath } }
 }
 if (!to.matched.some(record => record.meta.requiresStaff)) return true

 if (!currentUser.value) {
   return { name: 'acceso', query: { redirect: to.fullPath } }
 }
 if (to.matched.some(record => record.meta.requiresAdmin) && currentUser.value.rol !== 'admin') {
   return { name: 'panel' }
 }
 if (!['admin', 'bibliotecario'].includes(currentUser.value.rol)) {
   return { name: 'inicio' }
 }
 return true
 })

 export default router