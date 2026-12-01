import { ref } from 'vue'
import { api } from '../services/api'

export const books = ref([])
export const authors = ref([])
export const categories = ref([])

export async function getAll(path, params = {}) {
  const items = []
  let skip = 0
  let total = 0

  do {
    const query = new URLSearchParams({ ...params, skip: String(skip), limit: '100' })
    const page = await api.get(`${path}?${query}`)
    items.push(...page.items)
    total = page.total
    skip += page.items.length
  } while (skip < total)

  return items
}

export async function loadBooks(params = {}) {
  const result = await getAll('/libros/', params)
  books.value = result
  return result
}

export async function loadAuthors(params = {}) {
  const result = await getAll('/autores', params)
  authors.value = result
  return result
}

export async function loadCategories() {
  const result = await getAll('/categorias')
  categories.value = result
  return result
}
