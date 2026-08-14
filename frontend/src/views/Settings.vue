<template>
  <div class="settings-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <div class="page-content">
        <div class="page-header">
          <h1>系统设置</h1>
          <p>自定义您的平台体验</p>
        </div>

        <div class="settings__grid">
          <!-- Left column -->
          <div class="settings__left">
            <!-- User Profile -->
            <div class="card settings__section">
              <div class="card-header">
                <h3><el-icon><User /></el-icon> 个人资料</h3>
                <el-button text type="primary" @click="saveProfile" :loading="savingProfile">
                  保存修改
                </el-button>
              </div>
              <el-form :model="profileForm" label-position="top" class="settings__form">
                <div class="settings__avatar-section">
                  <el-avatar :size="72" :src="userStore.userAvatar" class="settings__avatar">
                    {{ userStore.displayName?.[0] }}
                  </el-avatar>
                  <el-button size="small" @click="triggerAvatarUpload">
                    <el-icon><Upload /></el-icon>
                    更换头像
                  </el-button>
                  <input
                    ref="avatarInput"
                    type="file"
                    accept="image/*"
                    style="display: none;"
                    @change="uploadAvatar"
                  />
                </div>
                <el-form-item label="用户名">
                  <el-input v-model="profileForm.username" disabled />
                </el-form-item>
                <el-form-item label="昵称">
                  <el-input v-model="profileForm.nickname" placeholder="设置您的昵称" />
                </el-form-item>
                <el-form-item label="邮箱">
                  <el-input v-model="profileForm.email" type="email" />
                </el-form-item>
                <el-form-item label="个人简介">
                  <el-input
                    v-model="profileForm.bio"
                    type="textarea"
                    :rows="3"
                    maxlength="200"
                    show-word-limit
                    placeholder="简单介绍一下自己..."
                  />
                </el-form-item>
              </el-form>
            </div>

            <!-- Notification Preferences -->
            <div class="card settings__section">
              <div class="card-header">
                <h3><el-icon><Bell /></el-icon> 通知偏好</h3>
              </div>
              <div class="settings__notification-list">
                <div class="settings__notification-item">
                  <div class="settings__notif-info">
                    <span class="settings__notif-title">情绪变化提醒</span>
                    <span class="settings__notif-desc">当检测到情绪显著变化时通知</span>
                  </div>
                  <el-switch v-model="notifications.emotionChange" />
                </div>
                <div class="settings__notification-item">
                  <div class="settings__notif-info">
                    <span class="settings__notif-title">每日情绪报告</span>
                    <span class="settings__notif-desc">每日推送情绪统计摘要</span>
                  </div>
                  <el-switch v-model="notifications.dailyReport" />
                </div>
                <div class="settings__notification-item">
                  <div class="settings__notif-info">
                    <span class="settings__notif-title">呼吸提醒</span>
                    <span class="settings__notif-desc">长时间检测到负面情绪时提醒深呼吸</span>
                  </div>
                  <el-switch v-model="notifications.breathingReminder" />
                </div>
                <div class="settings__notification-item">
                  <div class="settings__notif-info">
                    <span class="settings__notif-title">系统通知</span>
                    <span class="settings__notif-desc">模型更新、功能发布等通知</span>
                  </div>
                  <el-switch v-model="notifications.system" />
                </div>
              </div>
            </div>
          </div>

          <!-- Right column -->
          <div class="settings__right">
            <!-- Fusion Strategy -->
            <div class="card settings__section">
              <div class="card-header">
                <h3><el-icon><Connection /></el-icon> 融合策略</h3>
                <el-tag size="small">{{ config.fusion_strategy === 'weighted' ? '加权融合' : '注意力融合' }}</el-tag>
              </div>
              <el-form label-position="top" class="settings__form">
                <el-form-item label="融合方式">
                  <el-radio-group v-model="config.fusion_strategy" class="settings__radio-cards">
                    <el-radio-button value="weighted">
                      <div class="settings__radio-content">
                        <el-icon><ScaleBalance /></el-icon>
                        <span>加权融合</span>
                        <small>按固定权重混合各模态</small>
                      </div>
                    </el-radio-button>
                    <el-radio-button value="attention">
                      <div class="settings__radio-content">
                        <el-icon><Aim /></el-icon>
                        <span>注意力融合</span>
                        <small>动态关注最可靠模态</small>
                      </div>
                    </el-radio-button>
                  </el-radio-group>
                </el-form-item>
              </el-form>
            </div>

            <!-- Modality Weights -->
            <div class="card settings__section">
              <div class="card-header">
                <h3><el-icon><Histogram /></el-icon> 模态权重</h3>
                <span class="settings__weight-hint">调整各模态在融合中的比重</span>
              </div>
              <div class="settings__weights">
                <div class="settings__weight-item">
                  <div class="settings__weight-header">
                    <div class="settings__weight-icon face">
                      <el-icon><Camera /></el-icon>
                    </div>
                    <span class="settings__weight-label">面部识别</span>
                    <span class="settings__weight-value">{{ Math.round(config.weights.face * 100) }}%</span>
                  </div>
                  <el-slider
                    v-model="config.weights.face"
                    :min="0"
                    :max="1"
                    :step="0.05"
                    :format-tooltip="v => `${Math.round(v * 100)}%`"
                    @input="normalizeWeights('face')"
                  />
                </div>
                <div class="settings__weight-item">
                  <div class="settings__weight-header">
                    <div class="settings__weight-icon voice">
                      <el-icon><Microphone /></el-icon>
                    </div>
                    <span class="settings__weight-label">语音识别</span>
                    <span class="settings__weight-value">{{ Math.round(config.weights.voice * 100) }}%</span>
                  </div>
                  <el-slider
                    v-model="config.weights.voice"
                    :min="0"
                    :max="1"
                    :step="0.05"
                    :format-tooltip="v => `${Math.round(v * 100)}%`"
                    @input="normalizeWeights('voice')"
                  />
                </div>
                <div class="settings__weight-item">
                  <div class="settings__weight-header">
                    <div class="settings__weight-icon text">
                      <el-icon><EditPen /></el-icon>
                    </div>
                    <span class="settings__weight-label">文本分析</span>
                    <span class="settings__weight-value">{{ Math.round(config.weights.text * 100) }}%</span>
                  </div>
                  <el-slider
                    v-model="config.weights.text"
                    :min="0"
                    :max="1"
                    :step="0.05"
                    :format-tooltip="v => `${Math.round(v * 100)}%`"
                    @input="normalizeWeights('text')"
                  />
                </div>
              </div>
            </div>

            <!-- UI Customization -->
            <div class="card settings__section">
              <div class="card-header">
                <h3><el-icon><MagicStick /></el-icon> UI 主题</h3>
              </div>
              <el-form label-position="top" class="settings__form">
                <el-form-item label="主题模式">
                  <el-radio-group v-model="uiSettings.themeMode" class="settings__theme-mode">
                    <el-radio-button value="auto">
                      <el-icon><Monitor /></el-icon>
                      跟随系统
                    </el-radio-button>
                    <el-radio-button value="light">
                      <el-icon><Sunny /></el-icon>
                      浅色
                    </el-radio-button>
                    <el-radio-button value="dark">
                      <el-icon><MoonNight /></el-icon>
                      深色
                    </el-radio-button>
                  </el-radio-group>
                </el-form-item>

                <el-form-item label="主色调">
                  <div class="settings__color-picker">
                    <div
                      v-for="color in presetColors"
                      :key="color"
                      class="settings__color-swatch"
                      :class="{ active: config.ui_theme === color }"
                      :style="{ background: color }"
                      @click="config.ui_theme = color"
                    />
                    <el-color-picker v-model="config.ui_theme" show-alpha size="small" />
                  </div>
                </el-form-item>

                <el-form-item label="动画速度">
                  <el-slider
                    v-model="uiSettings.animationSpeed"
                    :min="0.5"
                    :max="2"
                    :step="0.25"
                    show-input
                    size="small"
                  />
                </el-form-item>

                <el-form-item label="卡片透明度">
                  <el-slider
                    v-model="uiSettings.cardOpacity"
                    :min="0.5"
                    :max="1"
                    :step="0.05"
                    show-input
                    size="small"
                  />
                </el-form-item>
              </el-form>
            </div>

            <!-- Save & Reset -->
            <div class="settings__actions">
              <el-button type="primary" size="large" @click="saveAllConfig" :loading="saving">
                <el-icon><Check /></el-icon>
                保存所有设置
              </el-button>
              <el-button size="large" @click="resetToDefaults">
                <el-icon><Refresh /></el-icon>
                恢复默认
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { configAPI, uploadAPI } from '@/api'
import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'

const userStore = useUserStore()

// Profile form
const profileForm = reactive({
  username: '',
  nickname: '',
  email: '',
  bio: ''
})
const savingProfile = ref(false)
const avatarInput = ref(null)

// Config
const config = reactive({
  fusion_strategy: 'weighted',
  weights: { face: 0.4, voice: 0.3, text: 0.3 },
  ui_theme: '#667eea'
})

// Notification preferences
const notifications = reactive({
  emotionChange: true,
  dailyReport: false,
  breathingReminder: true,
  system: true
})

// UI settings
const uiSettings = reactive({
  themeMode: 'auto',
  animationSpeed: 1,
  cardOpacity: 0.85
})

const saving = ref(false)

// Preset colors
const presetColors = [
  '#667eea', '#764ba2', '#f6d365', '#fda085',
  '#ff6b6b', '#a8c0ff', '#4facfe', '#11998e',
  '#f093fb', '#f5af19'
]

// Load user profile
function loadProfile() {
  if (userStore.profile) {
    profileForm.username = userStore.profile.username || ''
    profileForm.nickname = userStore.profile.nickname || ''
    profileForm.email = userStore.profile.email || ''
    profileForm.bio = userStore.profile.bio || ''
  }
}

async function saveProfile() {
  savingProfile.value = true
  try {
    await userStore.updateProfile({
      nickname: profileForm.nickname,
      email: profileForm.email,
      bio: profileForm.bio
    })
  } catch (e) {
    console.error('Save profile failed:', e)
  } finally {
    savingProfile.value = false
  }
}

function triggerAvatarUpload() {
  avatarInput.value?.click()
}

async function uploadAvatar(e) {
  const file = e.target.files?.[0]
  if (!file) return
  try {
    await uploadAPI.uploadAvatar(file)
    await userStore.fetchProfile()
  } catch (e) {
    console.error('Avatar upload failed:', e)
  }
}

// Normalize weights to sum to 1
function normalizeWeights(changed) {
  const keys = ['face', 'voice', 'text']
  const others = keys.filter(k => k !== changed)
  const totalOthers = others.reduce((sum, k) => sum + config.weights[k], 0)
  const remaining = 1 - config.weights[changed]

  if (totalOthers > 0) {
    others.forEach(k => {
      config.weights[k] = Math.round((config.weights[k] / totalOthers) * remaining * 100) / 100
    })
  } else {
    // Equal distribution
    others.forEach(k => {
      config.weights[k] = remaining / 2
    })
  }
}

// Load saved config
async function loadConfig() {
  try {
    const res = await configAPI.getConfig()
    const data = res.data
    if (data.fusion_strategy) config.fusion_strategy = data.fusion_strategy
    if (data.weights) Object.assign(config.weights, data.weights)
    if (data.ui_theme) config.ui_theme = data.ui_theme
    if (data.notifications) Object.assign(notifications, data.notifications)
    if (data.ui_settings) Object.assign(uiSettings, data.ui_settings)
  } catch (e) {
    console.log('Using default config')
  }
}

async function saveAllConfig() {
  saving.value = true
  try {
    await configAPI.updateConfig({
      fusion_strategy: config.fusion_strategy,
      weights: config.weights,
      ui_theme: config.ui_theme,
      notifications: { ...notifications },
      ui_settings: { ...uiSettings }
    })
  } catch (e) {
    console.error('Save config failed:', e)
  } finally {
    saving.value = false
  }
}

async function resetToDefaults() {
  try {
    await configAPI.resetConfig()
    config.fusion_strategy = 'weighted'
    config.weights = { face: 0.4, voice: 0.3, text: 0.3 }
    config.ui_theme = '#667eea'
    notifications.emotionChange = true
    notifications.dailyReport = false
    notifications.breathingReminder = true
    notifications.system = true
    uiSettings.themeMode = 'auto'
    uiSettings.animationSpeed = 1
    uiSettings.cardOpacity = 0.85
  } catch (e) {
    console.error('Reset config failed:', e)
  }
}

onMounted(() => {
  loadProfile()
  loadConfig()
})
</script>

<style lang="scss" scoped>
.settings {
  &__grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    align-items: start;
  }

  &__left, &__right {
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  &__section {
    animation: fadeInUp 0.5s ease;
  }

  &__form {
    :deep(.el-form-item) {
      margin-bottom: 18px;
    }
    :deep(.el-form-item__label) {
      font-weight: 600;
      font-size: 0.85rem;
      color: var(--text-secondary);
      padding-bottom: 4px;
    }
  }

  &__avatar-section {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--border-color);
  }

  &__avatar {
    border: 2px solid var(--emotion-primary);
    box-shadow: 0 4px 12px var(--emotion-shadow);
  }

  // Notification list
  &__notification-list {
    display: flex;
    flex-direction: column;
  }

  &__notification-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 0;
    border-bottom: 1px solid var(--border-color);

    &:last-child {
      border-bottom: none;
    }
  }

  &__notif-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  &__notif-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__notif-desc {
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  // Radio cards
  &__radio-cards {
    display: flex;
    gap: 12px;
    width: 100%;

    .el-radio-button {
      flex: 1;
    }

    :deep(.el-radio-button__inner) {
      width: 100%;
      padding: 16px;
      border-radius: var(--border-radius-sm) !important;
      border: 1px solid var(--border-color);
      background: var(--bg-secondary);
      height: auto;
      transition: all var(--transition-fast);

      &:hover {
        border-color: var(--emotion-primary);
      }
    }

    :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
      background: var(--emotion-light);
      border-color: var(--emotion-primary);
      color: var(--emotion-primary);
      box-shadow: none;
    }
  }

  &__radio-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;

    .el-icon {
      font-size: 1.3rem;
      margin-bottom: 4px;
    }

    span {
      font-weight: 600;
      font-size: 0.9rem;
    }

    small {
      font-size: 0.75rem;
      color: var(--text-muted);
      font-weight: 400;
    }
  }

  // Weights
  &__weight-hint {
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  &__weights {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  &__weight-item {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  &__weight-header {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__weight-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 0.9rem;

    &.face { background: linear-gradient(135deg, #667eea, #764ba2); }
    &.voice { background: linear-gradient(135deg, #f093fb, #f5576c); }
    &.text { background: linear-gradient(135deg, #4facfe, #00f2fe); }
  }

  &__weight-label {
    flex: 1;
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--text-primary);
  }

  &__weight-value {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--emotion-primary);
  }

  // Theme mode
  &__theme-mode {
    display: flex;
    width: 100%;

    .el-radio-button {
      flex: 1;

      :deep(.el-radio-button__inner) {
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        font-size: 0.9rem;
      }
    }
  }

  // Color picker
  &__color-picker {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }

  &__color-swatch {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    cursor: pointer;
    border: 2px solid transparent;
    transition: all var(--transition-fast);

    &:hover {
      transform: scale(1.15);
    }

    &.active {
      border-color: var(--text-primary);
      box-shadow: 0 0 12px rgba(0,0,0,0.15);
    }
  }

  // Actions
  &__actions {
    display: flex;
    gap: 12px;
    margin-top: 8px;
  }

  @media (max-width: 1024px) {
    &__grid {
      grid-template-columns: 1fr;
    }
  }
}
</style>
