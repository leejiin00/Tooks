import { defineStore } from 'pinia'
import { supabase, getAccessToken } from '../lib/supabase'
import { useToastStore } from './toast'

const UNDO_DELAY = 5000

export const useWardrobeStore = defineStore('wardrobe', {
  state: () => ({
    items: [],
    errorMessage: null,
    pendingDeletes: {},
  }),
  actions: {
    async fetchWardrobe() {
      const { data, error } = await supabase.from('clothing_items').select('*')
      if (error) throw error
      this.items = data
    },
    async processAndUploadImage(file, userId, category) {
      this.errorMessage = null

      try {
        const processResponse = await fetch(`${import.meta.env.VITE_API_URL}/api/process-image`, {
          method: 'POST',
          body: (() => {
            const formData = new FormData()
            formData.append('file', file)
            return formData
          })(),
        })

        if (!processResponse.ok) {
          const errorBody = await processResponse.json()
          throw new Error(errorBody.detail)
        }

        const webpBlob = await processResponse.blob()
        const fileName = `${userId}/${crypto.randomUUID()}.webp`

        const { error: uploadError } = await supabase.storage
          .from('clothing')
          .upload(fileName, webpBlob, { contentType: 'image/webp' })
        if (uploadError) throw uploadError

        const { data: publicUrlData } = supabase.storage
          .from('clothing')
          .getPublicUrl(fileName)

        const createFormData = new FormData()
        createFormData.append('file', webpBlob)
        createFormData.append('image_url', publicUrlData.publicUrl)
        createFormData.append('category', category)

        const token = await getAccessToken()
        const createResponse = await fetch(`${import.meta.env.VITE_API_URL}/api/clothing-items`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
          body: createFormData,
        })

        if (!createResponse.ok) {
          const errorBody = await createResponse.json()
          throw new Error(errorBody.detail)
        }
      } catch (err) {
        this.errorMessage = err.message
      }
    },
    async updateCategory(id, category) {
      const { error } = await supabase.from('clothing_items').update({ category }).eq('id', id)
      if (error) throw error

      const item = this.items.find((i) => i.id === id)
      if (item) item.category = category
    },
    async updateCategoryBulk(ids, category) {
      const { error } = await supabase.from('clothing_items').update({ category }).in('id', ids)
      if (error) throw error

      this.items.forEach((item) => {
        if (ids.includes(item.id)) item.category = category
      })
    },
    async commitDelete(id) {
      const pending = this.pendingDeletes[id]
      if (!pending) return
      delete this.pendingDeletes[id]

      try {
        const token = await getAccessToken()
        const response = await fetch(`${import.meta.env.VITE_API_URL}/api/clothing-items/${id}`, {
          method: 'DELETE',
          headers: { Authorization: `Bearer ${token}` },
        })
        if (!response.ok) throw new Error((await response.json()).detail)
      } catch (err) {
        this.items.push(pending.item)
        useToastStore().show({ message: `Échec de la suppression : ${err.message}` })
      }
    },
    requestDelete(id) {
      const index = this.items.findIndex((item) => item.id === id)
      if (index === -1) return
      const [item] = this.items.splice(index, 1)

      const timeoutId = setTimeout(() => this.commitDelete(id), UNDO_DELAY)
      this.pendingDeletes[id] = { item, timeoutId }

      useToastStore().show({
        message: 'Vêtement supprimé',
        actionLabel: 'Annuler',
        duration: UNDO_DELAY,
        onAction: () => this.undoDelete(id),
      })
    },
    requestDeleteMany(ids) {
      const removedItems = []
      ids.forEach((id) => {
        const index = this.items.findIndex((item) => item.id === id)
        if (index === -1) return
        const [item] = this.items.splice(index, 1)
        removedItems.push(item)

        const timeoutId = setTimeout(() => this.commitDelete(id), UNDO_DELAY)
        this.pendingDeletes[id] = { item, timeoutId }
      })

      useToastStore().show({
        message: `${removedItems.length} vêtements supprimés`,
        actionLabel: 'Annuler',
        duration: UNDO_DELAY,
        onAction: () => ids.forEach((id) => this.undoDelete(id)),
      })
    },
    undoDelete(id) {
      const pending = this.pendingDeletes[id]
      if (!pending) return
      clearTimeout(pending.timeoutId)
      delete this.pendingDeletes[id]
      this.items.push(pending.item)
    },
  },
})
