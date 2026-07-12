<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useWardrobeStore } from '../stores/wardrobe'
import { useAuthStore } from '../stores/auth'
import { useToastStore } from '../stores/toast'

const wardrobeStore = useWardrobeStore()
const authStore = useAuthStore()
const toastStore = useToastStore()
const router = useRouter()
const previewUrl = ref(null)
const selectedFile = ref(null)
const analyzing = ref(false)
const category = ref('Hauts')

const categories = ['Hauts', 'Bas', 'Chaussures', 'Accessoires']

function onFileChange(event) {
  const file = event.target.files[0]
  if (!file) return

  wardrobeStore.errorMessage = null
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
}

function retake() {
  selectedFile.value = null
  previewUrl.value = null
  wardrobeStore.errorMessage = null
}

async function confirm() {
  if (!selectedFile.value) return

  analyzing.value = true
  await wardrobeStore.processAndUploadImage(selectedFile.value, authStore.user.id, category.value)
  analyzing.value = false

  if (!wardrobeStore.errorMessage) {
    retake()
    toastStore.show({ message: 'Vêtement ajouté !' })
    router.push('/')
  }
}

function close() {
  router.push('/')
}
</script>

<template>
  <div class="camera-capture">
    <button class="close-btn" type="button" aria-label="Fermer" @click="close">✕</button>

    <header class="view-header">
      <h1>Ajouter un vêtement</h1>
      <p class="subtitle">Photographiez la pièce sur un fond uni pour un meilleur résultat</p>
    </header>

    <div v-if="wardrobeStore.errorMessage" class="error-banner" role="alert">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
      {{ wardrobeStore.errorMessage }}
    </div>

    <div class="stage card">
      <div v-if="!previewUrl" class="dropzone">
        <label class="dropzone-label">
          <input type="file" accept="image/*" capture="environment" @change="onFileChange" />
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#A1A1AA" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>
          <span>Prendre ou importer une photo</span>
        </label>
      </div>

      <div v-else class="preview">
        <div class="image-frame">
          <img :src="previewUrl" alt="Aperçu du vêtement" />
        </div>

        <div v-if="analyzing" class="analyzing-overlay">
          <div class="spinner" aria-hidden="true"></div>
          <p class="loading-text">Détection du vêtement…</p>
        </div>
      </div>
    </div>

    <div v-if="previewUrl" class="category-select">
      <label for="category">Catégorie</label>
      <select id="category" v-model="category" :disabled="analyzing">
        <option v-for="option in categories" :key="option" :value="option">{{ option }}</option>
      </select>
    </div>

    <div v-if="previewUrl" class="controls">
      <button class="btn-ghost" type="button" :disabled="analyzing" @click="retake">
        Reprendre
      </button>
      <button class="btn-accent" type="button" :disabled="analyzing" @click="confirm">
        Confirmer
      </button>
    </div>
  </div>
</template>

<style scoped>
.camera-capture {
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

  position: relative;
  min-height: 100vh;
  background: var(--bg-app);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, sans-serif;
  padding: 32px 24px 48px;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.close-btn {
  position: absolute;
  top: 20px;
  right: 20px;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-card);
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  cursor: pointer;
  font-size: 14px;
  transition: color 0.2s ease, background 0.2s ease;
}

.close-btn:hover {
  color: var(--text-primary);
  background: rgba(255, 255, 255, 0.06);
}

.close-btn:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.view-header {
  text-align: center;
  margin-bottom: 24px;
  max-width: 420px;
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
  width: 100%;
  max-width: 420px;
  box-sizing: border-box;
}

.card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-card);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 20px;
}

.stage {
  width: 100%;
  max-width: 420px;
  aspect-ratio: 3 / 4;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.dropzone {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  border: 1px dashed rgba(255, 255, 255, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
}

.dropzone-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
}

.dropzone-label input {
  display: none;
}

.preview {
  position: relative;
  width: 100%;
  height: 100%;
}

.image-frame {
  width: 100%;
  height: 100%;
  background: #ffffff;
  border-radius: 12px;
  padding: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.image-frame img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.analyzing-overlay {
  position: absolute;
  inset: 0;
  background: rgba(10, 10, 11, 0.72);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14px;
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

.category-select {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 20px;
  width: 100%;
  max-width: 420px;
  font-size: 14px;
  color: var(--text-secondary);
}

.category-select select {
  background: var(--bg-card);
  color: var(--text-primary);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 8px 12px;
  font-family: inherit;
  font-size: 14px;
}

.controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 20px;
  width: 100%;
  max-width: 420px;
}

.btn-ghost {
  background: transparent;
  color: var(--text-secondary);
  border: none;
  font-family: inherit;
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  padding: 12px 16px;
  border-radius: 12px;
  transition: color 0.2s ease, background 0.2s ease;
}

.btn-ghost:hover:not(:disabled) {
  color: var(--text-primary);
  background: rgba(255, 255, 255, 0.06);
}

.btn-ghost:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-ghost:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.btn-accent {
  background: var(--accent-bg);
  color: var(--accent-text);
  border: none;
  border-radius: var(--radius-pill);
  padding: 12px 28px;
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s ease;
  flex: 1;
}

.btn-accent:hover:not(:disabled) {
  opacity: 0.85;
}

.btn-accent:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-accent:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}
</style>
