import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/api'
import router from '@/router'

export const useUserStore = defineStore('user', () => {
  // State
  const token = ref(localStorage.getItem('token') || '')
  const profile = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const isLoggedIn = computed(() => !!token.value)
  const userAvatar = computed(() => {
    return profile.value?.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${profile.value?.username || 'guest'}`
  })
  const displayName = computed(() => {
    return profile.value?.nickname || profile.value?.username || 'Guest'
  })

  // Actions
  async function login(credentials) {
    loading.value = true
    error.value = null
    try {
      const res = await authAPI.login(credentials)
      token.value = res.data.access_token
      localStorage.setItem('token', res.data.access_token)
      await fetchProfile()
      return res
    } catch (e) {
      error.value = e.response?.data?.detail || '登录失败，请检查账号密码'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function register(data) {
    loading.value = true
    error.value = null
    try {
      const res = await authAPI.register(data)
      // Auto-login after registration
      token.value = res.data.access_token
      localStorage.setItem('token', res.data.access_token)
      await fetchProfile()
      return res
    } catch (e) {
      error.value = e.response?.data?.detail || '注册失败，请稍后重试'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function fetchProfile() {
    if (!token.value) return
    try {
      const res = await authAPI.getProfile()
      profile.value = res.data
    } catch (e) {
      throw e
    }
  }

  async function updateProfile(data) {
    loading.value = true
    try {
      const res = await authAPI.updateProfile(data)
      profile.value = res.data
      return res
    } catch (e) {
      error.value = e.response?.data?.detail || '更新失败'
      throw e
    } finally {
      loading.value = false
    }
  }

  function logout() {
    token.value = ''
    profile.value = null
    localStorage.removeItem('token')
    router.push('/login')
  }

  return {
    token,
    profile,
    loading,
    error,
    isLoggedIn,
    userAvatar,
    displayName,
    login,
    register,
    fetchProfile,
    updateProfile,
    logout
  }
})
