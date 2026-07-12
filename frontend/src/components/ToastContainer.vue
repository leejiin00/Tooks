<script setup>
import { useToastStore } from '../stores/toast'

const toastStore = useToastStore()
</script>

<template>
  <div class="toast-container">
    <div v-for="toast in toastStore.toasts" :key="toast.id" class="toast">
      <span class="toast-message">{{ toast.message }}</span>
      <button
        v-if="toast.actionLabel"
        class="toast-action"
        type="button"
        @click="toastStore.runAction(toast.id)"
      >
        {{ toast.actionLabel }}
      </button>
      <button class="toast-close" type="button" aria-label="Fermer" @click="toastStore.dismiss(toast.id)">
        ✕
      </button>
    </div>
  </div>
</template>

<style scoped>
.toast-container {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  gap: 10px;
  z-index: 1000;
  width: calc(100% - 48px);
  max-width: 380px;
}

.toast {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #18181b;
  color: #ededed;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  padding: 12px 14px;
  font-family: 'Inter', system-ui, sans-serif;
  font-size: 14px;
}

.toast-message {
  flex: 1;
}

.toast-action {
  background: #ffffff;
  color: #0a0a0b;
  border: none;
  border-radius: 999px;
  padding: 6px 12px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}

.toast-close {
  background: transparent;
  border: none;
  color: #a1a1aa;
  cursor: pointer;
  font-size: 13px;
  padding: 4px;
}

.toast-close:hover {
  color: #ededed;
}
</style>
