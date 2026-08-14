<template>
  <div class="app" :class="[themeClass, { 'is-dark': isDark }]">
    <div class="app__bg" :style="bgGradient"></div>
    <router-view v-slot="{ Component, route }">
      <transition :name="transitionName" mode="out-in">
        <component :is="Component" :key="route.path" />
      </transition>
    </router-view>

    <!-- Global loading overlay -->
    <transition name="fade">
      <div v-if="globalLoading" class="app__loading">
        <div class="app__loading-spinner">
          <div class="app__loading-ring"></div>
          <span>{{ loadingText }}</span>
        </div>
      </div>
    </transition>

    <!-- Toast notifications -->
    <teleport to="body">
      <div class="app__toasts">
        <transition-group name="toast-slide">
          <div
            v-for="toast in toasts"
            :key="toast.id"
            class="app__toast"
            :class="`app__toast--${toast.type}`"
          >
            <el-icon class="app__toast-icon">
              <component :is="toast.icon" />
            </el-icon>
            <span>{{ toast.message }}</span>
          </div>
        </transition-group>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { computed, ref, provide, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useEmotionStore } from '@/stores/emotion'

const router = useRouter()
const userStore = useUserStore()
const emotionStore = useEmotionStore()

const isDark = ref(false)
const globalLoading = ref(false)
const loadingText = ref('加载中...')
const transitionName = ref('fade-slide')
const toasts = ref([])
let toastId = 0

// Computed theme class based on current emotion
const themeClass = computed(() => {
  const emotion = emotionStore.currentEmotion
  return emotion ? `theme-${emotion}` : 'theme-neutral'
})

// Background gradient based on emotion
const bgGradient = computed(() => {
  const emotion = emotionStore.currentEmotion
  const gradients = {
    happy: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    sad: 'linear-gradient(135deg, #a8c0ff 0%, #3f2b96 100%)',
    angry: 'linear-gradient(135deg, #ff6b6b 0%, #c0392b 100%)',
    fear: 'linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)',
    surprise: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    disgust: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    neutral: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    anxious: 'linear-gradient(135deg, #f5af19 0%, #f12711 100%)',
    calm: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)'
  }
  return `background: ${gradients[emotion] || gradients.neutral};`
})

// Provide global methods to child components
provide('showToast', (message, type = 'info') => {
  const icons = {
    success: 'CircleCheck',
    error: 'CircleClose',
    warning: 'WarningFilled',
    info: 'InfoFilled'
  }
  toasts.value.push({
    id: ++toastId,
    message,
    type,
    icon: icons[type] || icons.info
  })
  setTimeout(() => {
    toasts.value = toasts.value.filter(t => t.id !== toastId - toasts.value.length + 1)
  }, 3000)
})

provide('setLoading', (val, text) => {
  globalLoading.value = val
  if (text) loadingText.value = text
})

// Auth check on mount
onMounted(async () => {
  const token = localStorage.getItem('token')
  if (token) {
    try {
      await userStore.fetchProfile()
      // Connect WebSocket for real-time emotions
      emotionStore.connectWebSocket()
    } catch {
      // Token invalid, clear and redirect to login
      userStore.logout()
      router.push('/login')
    }
  } else {
    router.push('/login')
  }
})

// Watch for emotion changes to update theme
watch(() => emotionStore.currentEmotion, () => {
  document.documentElement.style.setProperty(
    '--transition-duration',
    '0.8s'
  )
})
</script>

<style lang="scss" scoped>
.app {
  min-height: 100vh;
  position: relative;
  transition: background 0.8s ease;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;

  &__bg {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: -1;
    transition: background 0.8s ease;
    opacity: 0.08;
  }

  &.is-dark {
    .app__bg {
      opacity: 0.15;
    }
  }

  &__loading {
    position: fixed;
    inset: 0;
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(0, 0, 0, 0.45);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
  }

  &__loading-spinner {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    color: #fff;
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 0.5px;
  }

  &__loading-ring {
    width: 48px;
    height: 48px;
    border: 3px solid rgba(255, 255, 255, 0.15);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  &__toasts {
    position: fixed;
    top: 24px;
    right: 24px;
    z-index: 10000;
    display: flex;
    flex-direction: column;
    gap: 8px;
    pointer-events: none;
  }

  &__toast {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 20px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(20px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
    font-size: 14px;
    font-weight: 500;
    color: #1a1a2e;
    pointer-events: auto;

    &--success { border-left: 3px solid #38ef7d; }
    &--error { border-left: 3px solid #ff6b6b; }
    &--warning { border-left: 3px solid #f5af19; }
    &--info { border-left: 3px solid #667eea; }
  }

  &__toast-icon {
    font-size: 18px;
    flex-shrink: 0;
  }
}

// Route transitions
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.toast-slide-enter-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}
.toast-slide-leave-active {
  transition: all 0.3s ease;
}
.toast-slide-enter-from {
  opacity: 0;
  transform: translateX(100%);
}
.toast-slide-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
