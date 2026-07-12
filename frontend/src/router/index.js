import { createRouter, createWebHistory } from 'vue-router'
import WardrobeView from '../views/WardrobeView.vue'
import CameraCapture from '../components/CameraCapture.vue'
import RecommendView from '../views/RecommendView.vue'
import LoginView from '../views/LoginView.vue'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', name: 'wardrobe', component: WardrobeView, meta: { requiresAuth: true } },
  { path: '/camera', name: 'camera', component: CameraCapture, meta: { requiresAuth: true } },
  { path: '/recommend', name: 'recommend', component: RecommendView, meta: { requiresAuth: true } },
  { path: '/login', name: 'login', component: LoginView },
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  if (!authStore.isReady) await authStore.init()

  if (to.meta.requiresAuth && !authStore.user) {
    return { name: 'login' }
  }

  if (to.name === 'login' && authStore.user) {
    return { name: 'wardrobe' }
  }
})
