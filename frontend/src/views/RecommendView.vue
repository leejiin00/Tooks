<script setup>
import { ref } from 'vue'
import { getAccessToken } from '../lib/supabase'

const isLoading = ref(false)
const recommendedOutfit = ref(null)
const error = ref('')

async function generateLook() {
  isLoading.value = true
  error.value = ''
  recommendedOutfit.value = null

  try {
    const token = await getAccessToken()
    const response = await fetch(`${import.meta.env.VITE_API_URL}/api/recommend-look`, {
      headers: { Authorization: `Bearer ${token}` },
    })
    if (!response.ok) {
      const errorBody = await response.json()
      throw new Error(errorBody.detail)
    }

    const data = await response.json()
    recommendedOutfit.value = {
      top: data.items.find((item) => item.category === 'Hauts'),
      bottom: data.items.find((item) => item.category === 'Bas'),
    }
  } catch (err) {
    error.value = err.message
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="recommend-view">
    <header class="view-header">
      <h1>Recommandations</h1>
      <p class="subtitle">Une tenue composée à partir de votre garde-robe</p>
    </header>

    <div v-if="error" class="error-banner" role="alert">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      {{ error }}
    </div>

    <div class="content">
      <button v-if="!recommendedOutfit && !isLoading" class="btn-accent" type="button" @click="generateLook">
        Générer une tenue avec l'IA
      </button>

      <div v-else-if="isLoading" class="loading-panel">
        <div class="spinner" aria-hidden="true"></div>
        <p class="loading-text">Analyse de votre garde-robe…</p>
      </div>

      <template v-else>
        <article class="outfit-card">
          <div class="outfit-grid">
            <div class="piece">
              <div class="image-frame">
                <img :src="recommendedOutfit.top?.image_url" alt="Haut" loading="lazy" />
              </div>
              <p class="piece-name">Haut</p>
            </div>
            <div class="piece">
              <div class="image-frame">
                <img :src="recommendedOutfit.bottom?.image_url" alt="Bas" loading="lazy" />
              </div>
              <p class="piece-name">Bas</p>
            </div>
          </div>
        </article>

        <button class="btn-accent" type="button" @click="generateLook">
          Essayer un autre style
        </button>
      </template>
    </div>
  </div>
</template>

<style scoped>
.recommend-view {
  --bg-app: #0a0a0b;
  --bg-card: #18181b;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --text-primary: #ededed;
  --text-secondary: #a1a1aa;
  --accent-bg: #ffffff;
  --accent-text: #0a0a0b;
  --radius-card: 16px;
  --radius-pill: 999px;
  --error-bg: rgba(239, 68, 68, 0.1);
  --error-text: #f87171;
  --error-border: rgba(239, 68, 68, 0.3);

  min-height: 100vh;
  background: var(--bg-app);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, sans-serif;
  padding: 32px 24px 64px;
  box-sizing: border-box;
}

.view-header {
  margin-bottom: 24px;
  text-align: center;
}

h1 {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 6px;
}

.subtitle {
  font-size: 15px;
  color: var(--text-secondary);
  margin: 0;
}

.error-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--error-bg);
  color: var(--error-text);
  border: 1px solid var(--error-border);
  border-radius: 12px;
  padding: 14px 16px;
  font-size: 13px;
  margin-bottom: 24px;
  max-width: 480px;
  margin-left: auto;
  margin-right: auto;
}

.content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24px;
  min-height: 60vh;
}

.btn-accent {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--accent-bg);
  color: var(--accent-text);
  border: none;
  border-radius: var(--radius-pill);
  padding: 14px 28px;
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.btn-accent:hover {
  opacity: 0.85;
}

.btn-accent:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.loading-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.spinner {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.15);
  border-top-color: #ffffff;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading-text {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.outfit-card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-card);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 20px;
  width: 100%;
  max-width: 420px;
}

.outfit-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.piece {
  display: flex;
  flex-direction: column;
  gap: 8px;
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

.piece-name {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
  text-align: center;
}
</style>
