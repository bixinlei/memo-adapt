<template>
  <div class="sidebar" :class="{ collapsed, mobile: isMobile, 'menu-open': mobileMenuOpen }">
    <!-- Logo -->
    <div class="sidebar__header">
      <div class="sidebar__logo">
        <div class="sidebar__logo-icon">
          <span class="sidebar__logo-emoji">{{ emotionInfo.emoji }}</span>
        </div>
        <transition name="fade">
          <div v-if="!collapsed" class="sidebar__logo-text">
            <span class="sidebar__logo-title">MemoAdapt</span>
            <span class="sidebar__logo-subtitle">情绪识别</span>
          </div>
        </transition>
      </div>
    </div>

    <!-- User info -->
    <div class="sidebar__user" @click="toggleCollapse">
      <div class="sidebar__avatar">
        <el-avatar :size="collapsed ? 36 : 44" :src="userStore.userAvatar">
          {{ userStore.displayName?.[0] }}
        </el-avatar>
        <span class="sidebar__status-dot" :class="emotionStore.connected ? 'online' : 'offline'" />
      </div>
      <transition name="fade">
        <div v-if="!collapsed" class="sidebar__user-info">
          <span class="sidebar__user-name">{{ userStore.displayName }}</span>
          <span class="sidebar__user-status">
            <span class="sidebar__status-indicator" :class="emotionStore.connected ? 'online' : 'offline'" />
            {{ emotionStore.connected ? '在线' : '离线' }}
          </span>
        </div>
      </transition>
    </div>

    <!-- Navigation Menu -->
    <el-menu
      :default-active="activeMenu"
      :collapse="collapsed"
      :collapse-transition="false"
      class="sidebar__menu"
      background-color="transparent"
      text-color="var(--text-secondary)"
      active-text-color="var(--emotion-primary)"
      @select="handleMenuSelect"
    >
      <el-menu-item index="/dashboard">
        <el-icon><Odometer /></el-icon>
        <template #title>仪表盘</template>
      </el-menu-item>
      <el-menu-item index="/history">
        <el-icon><Timer /></el-icon>
        <template #title>历史记录</template>
      </el-menu-item>
      <el-menu-item index="/community">
        <el-icon><ChatDotSquare /></el-icon>
        <template #title>心情社区</template>
      </el-menu-item>
      <el-menu-item index="/settings">
        <el-icon><Setting /></el-icon>
        <template #title>系统设置</template>
      </el-menu-item>
      <el-menu-item index="/entertainment">
        <el-icon><Headset /></el-icon>
        <template #title>娱乐中心</template>
      </el-menu-item>
      <el-menu-item index="/explore">
        <el-icon><Compass /></el-icon>
        <template #title>探索发现</template>
      </el-menu-item>
    </el-menu>

    <!-- Emotion indicator at bottom -->
    <div class="sidebar__emotion-indicator" :class="{ collapsed }">
      <div class="sidebar__emotion-bar" :style="{ background: emotionInfo.gradient }"></div>
      <transition name="fade">
        <div v-if="!collapsed" class="sidebar__emotion-label">
          <span>{{ emotionInfo.emoji }}</span>
          <span>{{ emotionInfo.label }}</span>
        </div>
      </transition>
    </div>

    <!-- Mobile overlay -->
    <div v-if="isMobile && mobileMenuOpen" class="sidebar__overlay" @click="closeMobile" />
  </div>
</template>

<script setup>
import { computed, ref, inject, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useEmotionStore } from '@/stores/emotion'
import { Headset, Compass, ChatDotSquare } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const emotionStore = useEmotionStore()

const collapsed = ref(false)
const isMobile = ref(false)
const mobileMenuOpen = ref(false)

const emotionInfo = computed(() => emotionStore.currentEmotionInfo)
const activeMenu = computed(() => route.path)

function handleMenuSelect(index) {
  router.push(index)
  if (isMobile.value) {
    mobileMenuOpen.value = false
  }
}

function toggleCollapse() {
  if (!isMobile.value) {
    collapsed.value = !collapsed.value
  } else {
    mobileMenuOpen.value = !mobileMenuOpen.value
  }
}

function closeMobile() {
  mobileMenuOpen.value = false
}

function checkMobile() {
  isMobile.value = window.innerWidth <= 768
  if (isMobile.value) {
    collapsed.value = false
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})

// Expose toggle for navbar hamburger
defineExpose({ toggleCollapse })
</script>

<style lang="scss" scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  width: var(--sidebar-width);
  background: var(--bg-sidebar);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-right: 1px solid var(--border-color);
  z-index: 1000;
  display: flex;
  flex-direction: column;
  transition: width var(--transition-normal), transform var(--transition-normal);
  overflow: hidden;

  &.collapsed {
    width: var(--sidebar-collapsed-width);
  }

  &__header {
    padding: 20px 16px 16px;
    flex-shrink: 0;
  }

  &__logo {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__logo-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: var(--emotion-gradient);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 12px var(--emotion-shadow);
    animation: emotion-pulse 3s ease-in-out infinite;
  }

  &__logo-emoji {
    font-size: 1.3rem;
  }

  &__logo-text {
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  &__logo-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-primary);
    white-space: nowrap;
  }

  &__logo-subtitle {
    font-size: 0.75rem;
    color: var(--text-muted);
    white-space: nowrap;
  }

  &__user {
    padding: 12px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    cursor: pointer;
    border-bottom: 1px solid var(--border-color);
    transition: background var(--transition-fast);

    &:hover {
      background: var(--emotion-light);
    }
  }

  &__avatar {
    position: relative;
    flex-shrink: 0;
  }

  &__status-dot {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    border: 2px solid var(--bg-sidebar);

    &.online {
      background: #38ef7d;
      box-shadow: 0 0 8px rgba(56, 239, 125, 0.5);
    }
    &.offline {
      background: #8a8aaa;
    }
  }

  &__user-info {
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  &__user-name {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
  }

  &__user-status {
    font-size: 0.75rem;
    color: var(--text-muted);
    display: flex;
    align-items: center;
    gap: 4px;
    white-space: nowrap;
  }

  &__status-indicator {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    &.online { background: #38ef7d; }
    &.offline { background: #8a8aaa; }
  }

  &__menu {
    flex: 1;
    border-right: none;
    padding: 8px 0;
    overflow-y: auto;

    .el-menu-item {
      margin: 2px 8px;
      border-radius: var(--border-radius-sm);
      height: 44px;
      line-height: 44px;
      font-weight: 500;
      transition: all var(--transition-fast);

      &:hover {
        background: var(--emotion-light);
      }

      &.is-active {
        background: var(--emotion-light);
        color: var(--emotion-primary) !important;
        font-weight: 600;
      }

      .el-icon {
        font-size: 18px;
      }
    }
  }

  &__emotion-indicator {
    flex-shrink: 0;
    padding: 12px 16px;
    margin: 8px;
    border-radius: var(--border-radius-sm);
    background: var(--emotion-light);
    overflow: hidden;
    position: relative;
    transition: padding var(--transition-normal);

    &.collapsed {
      padding: 8px;
    }
  }

  &__emotion-bar {
    height: 4px;
    border-radius: 2px;
    margin-bottom: 6px;
    transition: background var(--transition-normal);
  }

  &__emotion-label {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-secondary);
    white-space: nowrap;
  }

  // Mobile styles
  @media (max-width: 768px) {
    transform: translateX(-100%);
    width: var(--sidebar-width) !important;

    &.menu-open {
      transform: translateX(0);
    }
  }

  &__overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.4);
    z-index: -1;
  }
}
</style>
