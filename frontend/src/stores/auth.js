import { defineStore } from 'pinia'
import { supabase } from '../lib/supabase'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    isReady: false,
    errorMessage: null,
  }),
  actions: {
    async init() {
      const { data } = await supabase.auth.getSession()
      this.user = data.session?.user ?? null
      this.isReady = true

      supabase.auth.onAuthStateChange((_event, session) => {
        this.user = session?.user ?? null
      })
    },
    async signUp(email, password) {
      this.errorMessage = null
      const { data, error } = await supabase.auth.signUp({ email, password })
      if (error) {
        this.errorMessage = error.message
        return false
      }
      this.user = data.user
      return true
    },
    async signIn(email, password) {
      this.errorMessage = null
      const { data, error } = await supabase.auth.signInWithPassword({ email, password })
      if (error) {
        this.errorMessage = error.message
        return false
      }
      this.user = data.user
      return true
    },
    async signOut() {
      await supabase.auth.signOut()
      this.user = null
    },
  },
})
