<template>
  <header class="navbar" :class="{ collapsed: sidebarCollapsed }">
    <div class="navbar__left">
      <button class="navbar__toggle" @click="toggleSidebar">
        <el-icon :size="20">
          <Fold v-if="!sidebarCollapsed" />
          <Expand v-else />
        </el-icon>
      </button>
      <div class="navbar__breadcrumb">
        <span class="navbar__title">{{ pageTitle }}</span>
      </div>
    </div>

    <div class="navbar__center">
      <EmotionBadge />
    </div>

    <div class="navbar__right">
      <!-- Connection status -->
      <div class="navbar__connection" :class="{ connected: emotionStore.connected }">
        <span class="navbar__connection-dot"></span>
        <span class="navbar__connection-text hide-mobile">
          {{ emotionStore.connected ? '实时连接' : '已断开' }}
        </span>
      </div>

      <!-- Theme toggle -->
      <button class="navbar__action-btn" @click="toggleDark">
        <el-icon :size="18">
          <MoonNight v-if="!isDark" />
          <Sunny v-else />
        </el-icon>
      </button>

      <!-- Notification bell -->
      <el-badge :value="notificationCount" :hidden="notificationCount === 0" class="navbar__badge">
        <button class="navbar__action-btn" @click="showNotifications = !showNotifications">
          <el-icon :size="18"><Bell /></el-icon>
        </button>
      </el-badge>

      <!-- User dropdown -->
      <el-dropdown trigger="click" @command="handleCommand">
        <div class="navbar__user">
          <el-avatar :size="32" :src="userStore.userAvatar">
            {{ userStore.displayName?.[0] }}
          </el-avatar>
          <span class="navbar__username hide-mobile">{{ userStore.displayName }}</span>
          <el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">
              <el-icon><User /></el-icon>个人资料
            </el-dropdown-item>
            <el-dropdown-item command="settings">
              <el-icon><Setting /></el-icon>系统设置
            </el-dropdown-item>
            <el-dropdown-item divided command="logout">
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>

    <!-- Notification panel -->
    <transition name="notif-slide">
      <div v-if="showNotifications" class="navbar__notif-panel">
        <div class="navbar__notif-header">
          <h4>通知</h4>
          <el-button text size="small" @click="showNotifications = false">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
        <div class="navbar__notif-list">
          <div class="empty-state" style="padding: 40px 20px;">
            <el-icon class="empty-icon" :size="36"><Bell /></el-icon>
            <span class="empty-text">暂无新通知</span>
          </div>
        </div>
      </div>
    </transition>
  </header>
</template>

<script setup>
import { ref, computed, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useEmotionStore } from '@/stores/emotion'
import EmotionBadge from './EmotionBadge.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const emotionStore = useEmotionStore()

const isDark = ref(false)
const showNotifications = ref(false)
const notificationCount = ref(0)
const sidebarCollapsed = ref(false)

const pageTitle = computed(() => {
  const titles = {
    '/dashboard': '仪表盘',
    '/history': '历史记录',
    '/settings': '系统设置',
    '/login': '登录'
  }
  return titles[route.path] || 'MemoAdapt'
})

function toggleDark() {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('is-dark', isDark.value)
}

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
  document.querySelector('.page-container')?.classList.toggle('sidebar-collapsed', sidebarCollapsed.value)
}

function handleCommand(command) {
  switch (command) {
    case 'profile':
      router.push('/settings')
      break
    case 'settings':
      router.push('/settings')
      break
    case 'logout':
      userStore.logout()
      break
  }
}
</script>

<style lang="scss" scoped>
.navbar {
  position: fixed;
  top: 0;
  left: var(--sidebar-width);
  right: 0;
  height: var(--navbar-height);
  background: var(--bg-sidebar);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-color);
  z-index: 999;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  transition: left var(--transition-normal);

  &.collapsed {
    left: var(--sidebar-collapsed-width);
  }

  &__left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  &__toggle {
    width: 36px;
    height: 36px;
    border: none;
    border-radius: 8px;
    background: transparent;
    color: var(--text-secondary);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all var(--transition-fast);

    &:hover {
      background: var(--emotion-light);
      color: var(--emotion-primary);
    }
  }

  &__breadcrumb {
    display: flex;
    align-items: center;
  }

  &__title {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__center {
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
  }

  &__right {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__connection {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 20px;
    background: rgba(138, 138, 170, 0.1);
    font-size: 0.8rem;
    color: var(--text-muted);
    transition: all var(--transition-fast);

    &.connected {
      background: rgba(56, 239, 125, 0.1);
      color: #38ef7d;
    }
  }

  &__connection-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--text-muted);

    .connected & {
      background: #38ef7d;
      box-shadow: 0 0 8px rgba(56, 239, 125, 0.5);
      animation: emotion-pulse 2s infinite;
    }
  }

  &__action-btn {
    width: 36px;
    height: 36px;
    border: none;
    border-radius: 8px;
    background: transparent;
    color: var(--text-secondary);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all var(--transition-fast);
    position: relative;

    &:hover {
      background: var(--emotion-light);
      color: var(--emotion-primary);
    }
  }

  &__badge {
    :deep(.el-badge__content) {
      background: var(--emotion-primary);
      border: 2px solid var(--bg-sidebar);
    }
  }

  &__user {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 4px 8px;
    border-radius: 8px;
    cursor: pointer;
    transition: background var(--transition-fast);

    &:hover {
      background: var(--emotion-light);
    }
  }

  &__username {
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--text-primary);
  }

  &__notif-panel {
    position: absolute;
    top: calc(var(--navbar-height) + 8px);
    right: 80px;
    width: 340px;
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    border-radius: var(--border-radius-md);
    box-shadow: var(--shadow-lg);
    border: 1px solid var(--border-color);
    overflow: hidden;
    z-index: 100;
  }

  &__notif-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border-color);

    h4 {
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--text-primary);
    }
  }

  &__notif-list {
    max-height: 300px;
    overflow-y: auto;
  }
}

.notif-slide-enter-active,
.notif-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.notif-slide-enter-from,
.notif-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.95);
}

@media (max-width: 768px) {
  .navbar {
    left: 0;
  }
}
</style>
