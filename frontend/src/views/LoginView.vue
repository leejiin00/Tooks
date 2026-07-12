<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const router = useRouter()

const mode = ref('signIn')
const email = ref('')
const password = ref('')
const isSubmitting = ref(false)

async function submit() {
  isSubmitting.value = true

  const success =
    mode.value === 'signIn'
      ? await authStore.signIn(email.value, password.value)
      : await authStore.signUp(email.value, password.value)

  isSubmitting.value = false

  if (success) {
    router.push('/')
  }
}

function toggleMode() {
  mode.value = mode.value === 'signIn' ? 'signUp' : 'signIn'
  authStore.errorMessage = null
}
</script>

<template>
  <div class="login-view">
    <div class="card">
      <h1>{{ mode === 'signIn' ? 'Connexion' : 'Créer un compte' }}</h1>

      <div v-if="authStore.errorMessage" class="error-banner" role="alert">
        {{ authStore.errorMessage }}
      </div>

      <form class="form" @submit.prevent="submit">
        <label class="field">
          <span>Email</span>
          <input v-model="email" type="email" required autocomplete="email" />
        </label>

        <label class="field">
          <span>Mot de passe</span>
          <input v-model="password" type="password" required autocomplete="current-password" />
        </label>

        <button class="btn-accent" type="submit" :disabled="isSubmitting">
          {{ mode === 'signIn' ? 'Se connecter' : "S'inscrire" }}
        </button>
      </form>

      <button class="btn-ghost" type="button" @click="toggleMode">
        {{ mode === 'signIn' ? "Pas de compte ? S'inscrire" : 'Déjà un compte ? Se connecter' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.login-view {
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
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
}

.card {
  width: 100%;
  max-width: 360px;
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-card);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 28px;
}

h1 {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 20px;
  text-align: center;
}

.error-banner {
  background: var(--error-bg);
  color: var(--error-text);
  border: 1px solid var(--error-border);
  border-radius: 12px;
  padding: 12px 14px;
  font-size: 13px;
  margin-bottom: 16px;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.field input {
  background: var(--bg-app);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  padding: 10px 12px;
  color: var(--text-primary);
  font-family: inherit;
  font-size: 15px;
}

.field input:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.btn-accent {
  background: var(--accent-bg);
  color: var(--accent-text);
  border: none;
  border-radius: var(--radius-pill);
  padding: 12px;
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s ease;
  margin-top: 4px;
}

.btn-accent:hover:not(:disabled) {
  opacity: 0.85;
}

.btn-accent:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-ghost {
  display: block;
  width: 100%;
  background: transparent;
  color: var(--text-secondary);
  border: none;
  font-family: inherit;
  font-size: 13px;
  cursor: pointer;
  margin-top: 16px;
  text-align: center;
}

.btn-ghost:hover {
  color: var(--text-primary);
}
</style>
