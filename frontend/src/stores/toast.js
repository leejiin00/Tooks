import { defineStore } from 'pinia'

let nextId = 1

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: [],
  }),
  actions: {
    show({ message, actionLabel, onAction, duration = 4000 }) {
      const id = nextId++
      this.toasts.push({ id, message, actionLabel, onAction })

      setTimeout(() => {
        this.dismiss(id)
      }, duration)

      return id
    },
    dismiss(id) {
      this.toasts = this.toasts.filter((toast) => toast.id !== id)
    },
    runAction(id) {
      const toast = this.toasts.find((t) => t.id === id)
      if (toast?.onAction) toast.onAction()
      this.dismiss(id)
    },
  },
})
