<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useWardrobeStore } from '../stores/wardrobe'
import { useAuthStore } from '../stores/auth'

const wardrobeStore = useWardrobeStore()
const authStore = useAuthStore()
const router = useRouter()
const isLoading = ref(true)
const activeFilter = ref('all')
const searchQuery = ref('')
const selectionMode = ref(false)
const selectedIds = ref(new Set())
const bulkCategory = ref('Hauts')

const filters = [
  { id: 'all', label: 'Tous' },
  { id: 'Hauts', label: 'Hauts' },
  { id: 'Bas', label: 'Bas' },
  { id: 'Chaussures', label: 'Chaussures' },
  { id: 'Accessoires', label: 'Accessoires' },
]

const categories = ['Hauts', 'Bas', 'Chaussures', 'Accessoires']

const filteredItems = computed(() => {
  let result = wardrobeStore.items

  if (activeFilter.value !== 'all') {
    result = result.filter((item) => item.category === activeFilter.value)
  }

  if (searchQuery.value.trim()) {
    const query = searchQuery.value.trim().toLowerCase()
    result = result.filter((item) => item.category?.toLowerCase().includes(query))
  }

  return result
})

function handleDelete(id) {
  wardrobeStore.requestDelete(id)
}

function handleCategoryChange(id, category) {
  wardrobeStore.updateCategory(id, category)
}

function toggleSelectionMode() {
  selectionMode.value = !selectionMode.value
  selectedIds.value = new Set()
}

function toggleSelected(id) {
  const next = new Set(selectedIds.value)
  if (next.has(id)) {
    next.delete(id)
  } else {
    next.add(id)
  }
  selectedIds.value = next
}

function bulkDelete() {
  wardrobeStore.requestDeleteMany([...selectedIds.value])
  toggleSelectionMode()
}

async function bulkChangeCategory() {
  await wardrobeStore.updateCategoryBulk([...selectedIds.value], bulkCategory.value)
  toggleSelectionMode()
}

async function handleLogout() {
  await authStore.signOut()
  router.push('/login')
}

onMounted(async () => {
  try {
    await wardrobeStore.fetchWardrobe()
  } finally {
    isLoading.value = false
  }
})
</script>

<template>
  <div class="wardrobe-view">
    <header class="view-header">
      <h1>Ma Garde-robe</h1>
      <div class="header-actions">
        <router-link to="/camera" class="btn-accent">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          Ajouter un vêtement
        </router-link>
        <button class="btn-ghost" type="button" @click="toggleSelectionMode">
          {{ selectionMode ? 'Annuler' : 'Sélectionner' }}
        </button>
        <button class="btn-ghost" type="button" @click="handleLogout">Déconnexion</button>
      </div>
    </header>

    <input
      v-model="searchQuery"
      type="search"
      class="search-input"
      aria-label="Rechercher par catégorie"
      placeholder="Rechercher par catégorie…"
    />

    <div class="filters" role="tablist" aria-label="Filtrer par catégorie">
      <button
        v-for="filter in filters"
        :key="filter.id"
        type="button"
        role="tab"
        class="filter-pill"
        :class="{ active: activeFilter === filter.id }"
        :aria-selected="activeFilter === filter.id"
        @click="activeFilter = filter.id"
      >
        {{ filter.label }}
      </button>
    </div>

    <div v-if="isLoading" class="grid">
      <div v-for="n in 8" :key="n" class="card skeleton-card">
        <div class="skeleton skeleton-image"></div>
        <div class="skeleton skeleton-line" style="width: 70%"></div>
      </div>
    </div>

    <div v-else-if="filteredItems.length === 0" class="empty-state">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#A1A1AA" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 4a2 2 0 1 1 2 2c0 1.5-2 2-2 3" />
        <path d="M3 10l9-5 9 5-2 2v9a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-9z" />
      </svg>
      <p class="empty-text">Votre garde-robe est vide pour cette catégorie.</p>
      <router-link to="/camera" class="btn-accent">Ajouter votre première pièce</router-link>
    </div>

    <div v-else class="grid">
      <article
        v-for="item in filteredItems"
        :key="item.id"
        class="card"
        :class="{ 'card--selected': selectedIds.has(item.id) }"
      >
        <input
          v-if="selectionMode"
          type="checkbox"
          class="select-checkbox"
          :aria-label="`Sélectionner ${item.category}`"
          :checked="selectedIds.has(item.id)"
          @change="toggleSelected(item.id)"
        />
        <button
          v-else
          class="delete-btn"
          type="button"
          aria-label="Supprimer"
          @click="handleDelete(item.id)"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>
        </button>
        <div class="image-frame">
          <img :src="item.image_url" :alt="item.category" loading="lazy" />
        </div>
        <div class="card-meta">
          <select
            class="category-select"
            aria-label="Catégorie du vêtement"
            :value="item.category"
            @change="handleCategoryChange(item.id, $event.target.value)"
          >
            <option v-for="option in categories" :key="option" :value="option">{{ option }}</option>
          </select>
        </div>
      </article>
    </div>

    <div v-if="selectionMode && selectedIds.size > 0" class="bulk-bar">
      <span class="bulk-count">{{ selectedIds.size }} sélectionné(s)</span>
      <select v-model="bulkCategory" class="category-select" aria-label="Nouvelle catégorie pour la sélection">
        <option v-for="option in categories" :key="option" :value="option">{{ option }}</option>
      </select>
      <button class="btn-ghost" type="button" @click="bulkChangeCategory">Appliquer</button>
      <button class="btn-danger" type="button" @click="bulkDelete">
        Supprimer ({{ selectedIds.size }})
      </button>
    </div>
  </div>
</template>

<style scoped>
.wardrobe-view {
  --bg-app: #0a0a0b;
  --bg-card: #18181b;
  --bg-card-hover: #1e1e22;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --text-primary: #ededed;
  --text-secondary: #a1a1aa;
  --accent-bg: #ffffff;
  --accent-text: #0a0a0b;
  --radius-card: 16px;
  --radius-pill: 999px;

  min-height: 100vh;
  background: var(--bg-app);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, sans-serif;
  padding: 32px 24px 96px;
  box-sizing: border-box;
}

.view-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

h1 {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-accent {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--accent-bg);
  color: var(--accent-text);
  border: none;
  border-radius: var(--radius-pill);
  padding: 12px 20px;
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
  transition: opacity 0.2s ease;
}

.btn-accent:hover {
  opacity: 0.85;
}

.btn-accent:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.btn-ghost {
  background: transparent;
  color: var(--text-secondary);
  border: none;
  font-family: inherit;
  font-size: 14px;
  cursor: pointer;
  padding: 8px 4px;
}

.btn-ghost:hover {
  color: var(--text-primary);
}

.btn-danger {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-pill);
  padding: 8px 16px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.search-input {
  width: 100%;
  background: var(--bg-card);
  color: var(--text-primary);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 10px 14px;
  font-family: inherit;
  font-size: 14px;
  margin-bottom: 16px;
  box-sizing: border-box;
}

.search-input:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
}

.filter-pill {
  background: var(--bg-card);
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-pill);
  padding: 8px 16px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease;
}

.filter-pill:hover {
  background: var(--bg-card-hover);
}

.filter-pill.active {
  background: var(--accent-bg);
  color: var(--accent-text);
  border-color: var(--accent-bg);
}

.filter-pill:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

@media (min-width: 768px) {
  .grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (min-width: 1200px) {
  .grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

.card {
  position: relative;
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-card);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 20px;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.card:hover {
  background: var(--bg-card-hover);
}

.card--selected {
  border-color: rgba(255, 255, 255, 0.4);
}

.delete-btn {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 1;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(10, 10, 11, 0.6);
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  cursor: pointer;
  transition: color 0.2s ease, background 0.2s ease;
}

.delete-btn:hover {
  color: #f87171;
  background: rgba(239, 68, 68, 0.1);
}

.delete-btn:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.select-checkbox {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 1;
  width: 20px;
  height: 20px;
  cursor: pointer;
}

.image-frame {
  background: #ffffff;
  border-radius: 12px;
  padding: 12px;
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.image-frame img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.card-meta {
  margin-top: 14px;
}

.category-select {
  width: 100%;
  background: var(--bg-app);
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 6px 8px;
  font-family: inherit;
  font-size: 13px;
}

.skeleton-card {
  cursor: default;
}

.skeleton {
  background: linear-gradient(90deg, #18181b 0%, #232326 50%, #18181b 100%);
  background-size: 200% 100%;
  animation: shimmer 1.4s ease-in-out infinite;
  border-radius: 8px;
}

.skeleton-image {
  aspect-ratio: 1;
  border-radius: 12px;
  margin-bottom: 14px;
}

.skeleton-line {
  height: 12px;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

.empty-state {
  min-height: 60vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 16px;
}

.empty-text {
  font-size: 15px;
  color: var(--text-secondary);
  margin: 0;
  max-width: 320px;
}

.bulk-bar {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-pill);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 10px 16px;
  z-index: 900;
}

.bulk-count {
  font-size: 13px;
  color: var(--text-primary);
  white-space: nowrap;
}
</style>
