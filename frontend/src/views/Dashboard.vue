<!-- Author: bixinlei -->
<template>
  <div class="dashboard-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <EmotionParticles
        :emotion="currentEmotion"
        :density="40"
        class="dashboard__particles-bg"
      />
      <div class="page-content">
        <!-- ============= QUICK LINKS ============= -->
        <div class="quick-links">
          <el-card class="quick-link-card" shadow="hover" @click="$router.push('/entertainment')">
            <div class="quick-link-icon">🎵</div>
            <div class="quick-link-title">娱乐中心</div>
            <div class="quick-link-desc">音乐放松 + 情绪游戏</div>
          </el-card>
          <el-card class="quick-link-card" shadow="hover" @click="$router.push('/explore')">
            <div class="quick-link-icon">📰</div>
            <div class="quick-link-title">探索发现</div>
            <div class="quick-link-desc">情绪资讯 + 心理知识</div>
          </el-card>
          <el-card class="quick-link-card" shadow="hover" @click="$router.push('/community')">
            <div class="quick-link-icon">💬</div>
            <div class="quick-link-title">心情社区</div>
            <div class="quick-link-desc">分享心情，互动交友</div>
          </el-card>
        </div>

        <!-- ============= TOP ROW: Hero + Quick Text ============= -->
        <div class="dashboard__grid dashboard__grid--top">
          <!-- HERO EMOTION DISPLAY -->
          <div class="card hero-card" :style="{ '--hero-gradient': emotionInfo.gradient, '--hero-color': emotionInfo.color }">
            <div class="hero-card__glow"></div>
            <div class="hero-card__body">
              <div class="hero-card__emoji-section">
                <div class="hero-card__emoji-wrap">
                  <div class="hero-card__emoji" :class="emojiAnimClass">{{ emotionInfo.emoji }}</div>
                  <div class="hero-card__pulse-ring" :style="{ background: emotionInfo.color }"></div>
                </div>
                <div class="hero-card__text">
                  <h2 class="hero-card__title">{{ emotionInfo.label }}</h2>
                  <span class="hero-card__subtitle">{{ currentEmotion }}</span>
                </div>
              </div>
              <div class="hero-card__confidence">
                <div class="hero-card__ring">
                  <svg viewBox="0 0 100 100" class="hero-card__ring-svg">
                    <circle cx="50" cy="50" r="44" fill="none" stroke="var(--border-color)" stroke-width="6"/>
                    <circle
                      cx="50" cy="50" r="44"
                      fill="none"
                      :stroke="emotionInfo.color"
                      stroke-width="6"
                      stroke-linecap="round"
                      :stroke-dasharray="`${confidencePercent * 2.76} 276`"
                      transform="rotate(-90 50 50)"
                      class="hero-card__ring-fill"
                    />
                  </svg>
                  <span class="hero-card__ring-value">{{ confidencePercent }}%</span>
                </div>
                <span class="hero-card__ring-label">置信度</span>
              </div>
            </div>
            <div class="hero-card__stats">
              <div class="hero-card__stat">
                <span class="hero-card__stat-value">{{ statistics.total_records || 0 }}</span>
                <span class="hero-card__stat-label">分析总数</span>
              </div>
              <div class="hero-card__stat">
                <span class="hero-card__stat-value">{{ emotionMap[statistics.dominant_emotion] || '-' }}</span>
                <span class="hero-card__stat-label">主导情绪</span>
              </div>
              <div class="hero-card__stat">
                <span class="hero-card__stat-value">{{ Math.round((statistics.average_confidence || 0) * 100) }}%</span>
                <span class="hero-card__stat-label">平均置信度</span>
              </div>
            </div>
          </div>

          <!-- QUICK TEXT ANALYSIS -->
          <div class="card quick-text-card">
            <div class="card-header">
              <h3>快捷文本分析</h3>
              <el-tag size="small" effect="plain">文本分析</el-tag>
            </div>
            <div class="quick-text-card__body">
              <el-input
                v-model="inputText"
                type="textarea"
                :rows="3"
                placeholder="输入文字以分析情绪… 例如：今天真是美好的一天！"
                :maxlength="500"
                show-word-limit
                class="quick-text-card__input"
              />
              <el-button
                type="primary"
                :loading="textLoading"
                :disabled="!inputText.trim()"
                @click="analyzeText"
                class="quick-text-card__btn"
              >
                <el-icon><MagicStick /></el-icon>
                分析情绪
              </el-button>
            </div>
            <transition name="fade-slide">
              <div v-if="lastAnalysis" class="quick-text-card__result">
                <div class="quick-text-card__result-header">
                  <span class="quick-text-card__result-emoji">{{ emotionInfo.emoji }}</span>
                  <div class="quick-text-card__result-info">
                    <span class="quick-text-card__result-name">{{ emotionInfo.label }}</span>
                    <span class="quick-text-card__result-conf">置信度 {{ confidencePercent }}%</span>
                  </div>
                  <div class="quick-text-card__result-bar-wrap">
                    <div
                      class="quick-text-card__result-bar"
                      :style="{ width: `${confidencePercent}%`, background: emotionInfo.gradient }"
                    ></div>
                  </div>
                </div>
                <div class="quick-text-card__scores">
                  <div v-for="(score, key) in emotionScores" :key="key" class="quick-text-card__score-row">
                    <span class="quick-text-card__score-label">{{ emojiMap[key] }} {{ labelMap[key] }}</span>
                    <div class="quick-text-card__score-track">
                      <div
                        class="quick-text-card__score-fill"
                        :style="{ width: `${Math.round(score * 100)}%`, background: colorMap[key] }"
                      ></div>
                    </div>
                    <span class="quick-text-card__score-value">{{ Math.round(score * 100) }}%</span>
                  </div>
                </div>
              </div>
            </transition>
            <div v-if="textError" class="quick-text-card__error">
              <el-icon><WarningFilled /></el-icon>
              <span>{{ textError }}</span>
            </div>
          </div>
        </div>

        <!-- ============= MID ROW: Camera + Content + Radar ============= -->
        <div class="dashboard__grid dashboard__grid--mid">
          <!-- CAMERA FEED + CONTENT CONNECTION -->
          <div class="card camera-card">
            <div class="card-header">
              <h3>实时摄像头</h3>
              <el-tag v-if="emotionStore.connected" size="small" type="success" effect="dark">实时</el-tag>
              <el-tag v-else size="small" type="info" effect="plain">离线</el-tag>
              <el-tag v-if="cameraBasedActive" size="small" type="warning" effect="dark" class="camera-card__link-tag">
                📷 → 推荐
              </el-tag>
            </div>
            <CameraFeed
              :emotion-store="emotionStore"
              class="camera-card__feed"
              @emotion-update="onCameraEmotion"
            />
            <!-- Visual connection line -->
            <div v-if="cameraBasedActive" class="camera-card__connection">
              <div class="camera-card__connection-line"></div>
              <span class="camera-card__connection-text">情绪数据流向推荐系统</span>
            </div>
          </div>

          <!-- CONTENT RECOMMENDATIONS -->
          <div class="card content-card">
            <div class="content-card__badge" v-if="cameraBasedActive">
              <span class="content-card__badge-icon">📷</span>
              <span class="content-card__badge-text">摄像头驱动</span>
            </div>
            <ContentPanel :emotion="currentEmotion" :camera-active="cameraBasedActive" />
          </div>

          <!-- EMOTION RADAR -->
          <div class="card radar-card">
            <div class="card-header">
              <h3>情绪维度雷达</h3>
              <el-tooltip content="展示七种情绪维度的当前分值" placement="top">
                <el-icon color="var(--text-muted)"><InfoFilled /></el-icon>
              </el-tooltip>
            </div>
            <div class="radar-card__chart">
              <MoodChart
                :data="emotionStore.radarData"
                :emotion="currentEmotion"
              />
            </div>
          </div>
        </div>

        <!-- ============= BOTTOM ROW: Modality + Adaptive + Breathing ============= -->
        <div class="dashboard__grid dashboard__grid--bottom">
          <!-- MODALITY COMPARISON -->
          <div class="card modality-card">
            <div class="card-header">
              <h3>模态对比</h3>
              <span class="modality-card__tag">Face / Voice / Text</span>
            </div>
            <div class="modality-card__list">
              <div
                v-for="(mod, key) in modalities"
                :key="key"
                class="modality-card__item"
              >
                <div class="modality-card__item-header">
                  <div class="modality-card__icon" :class="`modality-card__icon--${key}`">
                    <el-icon><Camera v-if="key === 'face'" /><Microphone v-if="key === 'voice'" /><EditPen v-if="key === 'text'" /></el-icon>
                  </div>
                  <div class="modality-card__item-info">
                    <span class="modality-card__item-name">{{ key === 'face' ? '面部' : key === 'voice' ? '语音' : '文本' }}</span>
                    <span class="modality-card__item-emotion">{{ emojiMap[mod.emotion] }} {{ labelMap[mod.emotion] }}</span>
                  </div>
                  <span class="modality-card__item-value">{{ Math.round(mod.confidence * 100) }}%</span>
                </div>
                <div class="modality-card__bar">
                  <div
                    class="modality-card__bar-fill"
                    :class="`modality-card__bar-fill--${key}`"
                    :style="{ width: `${Math.round(mod.confidence * 100)}%` }"
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <!-- ADAPTIVE UI PREVIEW -->
          <div class="card adaptive-card">
            <div class="card-header">
              <h3>自适应UI预览</h3>
              <el-tag size="small" :color="emotionInfo.color" effect="dark" style="border:none;">
                {{ emotionInfo.label }} 主题
              </el-tag>
            </div>
            <div class="adaptive-card__body">
              <div class="adaptive-card__preview" :style="{ borderColor: emotionInfo.color, background: emotionInfo.gradient + '12' }">
                <div class="adaptive-card__swatches">
                  <div
                    v-for="(c, i) in colorPalette"
                    :key="i"
                    class="adaptive-card__swatch"
                    :style="{ background: c, animationDelay: `${i * 0.08}s` }"
                    :title="c"
                  ></div>
                </div>
                <div class="adaptive-card__recs">
                  <div class="adaptive-card__rec">
                    <el-icon><EditPen /></el-icon>
                    <span>字体: <strong>{{ recommendFont }}</strong></span>
                  </div>
                  <div class="adaptive-card__rec">
                    <el-icon><Grid /></el-icon>
                    <span>布局: <strong>{{ recommendLayout }}</strong></span>
                  </div>
                  <div class="adaptive-card__rec">
                    <el-icon><Clock /></el-icon>
                    <span>节奏: <strong>{{ recommendRhythm }}</strong></span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- BREATHING GUIDE -->
          <div class="card breathing-card">
            <RelaxGuide />
          </div>
        </div>

        <!-- ============= FULL WIDTH: Emotion Timeline ============= -->
        <div class="card timeline-card">
          <div class="card-header">
            <h3>情绪时间线</h3>
            <div class="timeline-card__header-right">
              <span class="timeline-card__count">{{ history.length }} 条记录</span>
              <el-button text type="primary" @click="$router.push('/history')">
                查看全部 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
          <div v-if="history.length === 0" class="timeline-card__empty">
            <el-icon :size="40"><DataBoard /></el-icon>
            <p>暂无情绪记录</p>
            <span>开始分析后将在此显示时间线</span>
          </div>
          <div v-else class="timeline-card__chart">
            <MoodTrend
              :history="history"
              :emotion="currentEmotion"
              :height="280"
            />
          </div>
        </div>

        <!-- ============= FULL WIDTH: Emotion Color Wall ============= -->
        <div class="card color-wall-card">
          <div class="card-header">
            <h3>情绪色墙</h3>
            <span class="color-wall-card__subtitle">当前: {{ emotionInfo.label }}</span>
          </div>
          <div class="color-wall-card__grid">
            <div
              v-for="(item, key) in colorWallData"
              :key="key"
              class="color-wall-card__item"
              :class="{ 'color-wall-card__item--active': key === currentEmotion }"
              :style="{ '--card-gradient': item.gradient, '--card-color': item.color }"
              @click="switchEmotion(key)"
            >
              <div class="color-wall-card__item-bg"></div>
              <div class="color-wall-card__item-content">
                <span class="color-wall-card__item-emoji">{{ item.emoji }}</span>
                <span class="color-wall-card__item-name">{{ item.label }}</span>
              </div>
              <div v-if="key === currentEmotion" class="color-wall-card__item-active">
                <el-icon><Check /></el-icon>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useEmotionStore } from '@/stores/emotion'
import { emotionAPI } from '@/api'

import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
import CameraFeed from '@/components/CameraFeed.vue'
import ContentPanel from '@/components/ContentPanel.vue'
import EmotionParticles from '@/components/EmotionParticles.vue'
import MoodChart from '@/components/MoodChart.vue'
import MoodTrend from '@/components/MoodTrend.vue'
import RelaxGuide from '@/components/RelaxGuide.vue'
import EmotionBadge from '@/components/EmotionBadge.vue'

// ==================== Store & Router ====================
const router = useRouter()
const emotionStore = useEmotionStore()

// ==================== Reactive Data ====================
const inputText = ref('')
const textLoading = ref(false)
const textError = ref('')
const lastAnalysis = ref(null)
const imagePreview = ref(null)
const imageAnalyzing = ref(false)
const imageResult = ref(null)
const cameraBasedActive = ref(false)

// ==================== Computed ====================
const currentEmotion = computed(() => emotionStore.currentEmotion || 'neutral')
const emotionScores = computed(() => emotionStore.emotionScores)
const confidence = computed(() => emotionStore.confidence)
const history = computed(() => emotionStore.history || [])
const modalities = computed(() => emotionStore.modalities)
const statistics = computed(() => emotionStore.statistics)
const emotionInfo = computed(() => emotionStore.currentEmotionInfo)

const confidencePercent = computed(() => Math.round((confidence.value || 0) * 100))

const emojiAnimClass = computed(() => {
  const map = {
    happy: 'emoji-bounce',
    sad: 'emoji-float',
    angry: 'emoji-shake',
    fear: 'emoji-tremble',
    surprise: 'emoji-pop',
    disgust: 'emoji-shake',
    neutral: 'emoji-float',
    anxious: 'emoji-tremble',
    calm: 'emoji-float'
  }
  return map[currentEmotion.value] || 'emoji-float'
})

// Emotion mappings
const emojiMap = {
  happy: '😊', sad: '😢', angry: '😠', fear: '😨',
  surprise: '😲', disgust: '🤢', neutral: '😐', anxious: '😰', calm: '😌'
}
const labelMap = {
  happy: '开心', sad: '悲伤', angry: '愤怒', fear: '恐惧',
  surprise: '惊喜', disgust: '厌恶', neutral: '平静', anxious: '焦虑', calm: '放松'
}
const colorMap = {
  happy: '#f6d365', sad: '#a8c0ff', angry: '#ff6b6b', fear: '#a18cd1',
  surprise: '#f093fb', disgust: '#4facfe', neutral: '#667eea', anxious: '#f5af19', calm: '#11998e'
}
const emotionMap = {
  happy: '😊', sad: '😢', angry: '😠', fear: '😨',
  surprise: '😲', disgust: '🤢', neutral: '😐', anxious: '😰', calm: '😌'
}

const colorWallData = computed(() => ({
  happy: { emoji: '😊', label: '开心', color: '#f6d365', gradient: 'linear-gradient(135deg, #f6d365, #fda085)' },
  sad: { emoji: '😢', label: '悲伤', color: '#a8c0ff', gradient: 'linear-gradient(135deg, #a8c0ff, #3f2b96)' },
  angry: { emoji: '😠', label: '愤怒', color: '#ff6b6b', gradient: 'linear-gradient(135deg, #ff6b6b, #c0392b)' },
  fear: { emoji: '😨', label: '恐惧', color: '#a18cd1', gradient: 'linear-gradient(135deg, #0f0c29, #302b63, #24243e)' },
  surprise: { emoji: '😲', label: '惊喜', color: '#f093fb', gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  disgust: { emoji: '🤢', label: '厌恶', color: '#4facfe', gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
  neutral: { emoji: '😐', label: '平静', color: '#667eea', gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
  anxious: { emoji: '😰', label: '焦虑', color: '#f5af19', gradient: 'linear-gradient(135deg, #f5af19, #f12711)' },
  calm: { emoji: '😌', label: '放松', color: '#11998e', gradient: 'linear-gradient(135deg, #11998e, #38ef7d)' }
}))

// Adaptive UI recommendations
const colorPalette = computed(() => {
  const base = emotionInfo.value.color || '#667eea'
  return [
    base,
    adjustColor(base, 20),
    adjustColor(base, -20),
    adjustColor(base, 40)
  ]
})
const recommendFont = computed(() => {
  const map = { happy: '圆体', sad: '手写体', angry: '黑体', fear: '细体', surprise: '圆体', disgust: '黑体', neutral: '宋体', anxious: '细体', calm: '宋体' }
  return map[currentEmotion.value] || '宋体'
})
const recommendLayout = computed(() => {
  const map = { happy: '宽松', sad: '紧凑', angry: '对称', fear: '居中', surprise: '错落', disgust: '对称', neutral: '标准', anxious: '简约', calm: '标准' }
  return map[currentEmotion.value] || '标准'
})
const recommendRhythm = computed(() => {
  const map = { happy: '快', sad: '慢', angry: '快', fear: '慢', surprise: '快', disgust: '中', neutral: '中', anxious: '快', calm: '慢' }
  return map[currentEmotion.value] || '中'
})

// ==================== Methods ====================
async function analyzeText() {
  if (!inputText.value.trim()) return
  textLoading.value = true
  textError.value = ''
  try {
    const res = await emotionStore.analyzeText(inputText.value)
    lastAnalysis.value = res
    inputText.value = ''
  } catch (e) {
    textError.value = e.response?.data?.detail || e.message || '分析失败，请重试'
  } finally {
    textLoading.value = false
  }
}

function onCameraEmotion(data) {
  cameraBasedActive.value = true
  if (data.emotion) {
    emotionStore.currentEmotion = data.emotion
  }
  if (data.scores) {
    emotionStore.emotionScores = data.scores
  }
  if (data.confidence !== undefined) {
    emotionStore.confidence = data.confidence
  }
}

async function handleImageUpload(file) {
  const reader = new FileReader()
  reader.onload = (e) => {
    imagePreview.value = e.target.result
  }
  reader.readAsDataURL(file.raw)
  imageResult.value = null
}

async function analyzeImage() {
  if (!imagePreview.value) return
  imageAnalyzing.value = true
  try {
    const res = await emotionAPI.analyzeImage({ image_data: imagePreview.value })
    imageResult.value = res.data
  } catch (e) {
    console.error('Image analysis failed:', e)
  } finally {
    imageAnalyzing.value = false
  }
}

function switchEmotion(key) {
  emotionStore.currentEmotion = key
  emotionStore.fetchVisualData(key)
}

function adjustColor(hex, percent) {
  const num = parseInt(hex.replace('#', ''), 16)
  const r = Math.min(255, Math.max(0, (num >> 16) + percent))
  const g = Math.min(255, Math.max(0, ((num >> 8) & 0x00FF) + percent))
  const b = Math.min(255, Math.max(0, (num & 0x0000FF) + percent))
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`
}

// ==================== Lifecycle ====================
onMounted(async () => {
  try {
    await emotionStore.fetchHistory({ limit: 50 })
  } catch (e) {
    console.warn('Failed to fetch history:', e)
  }
  try {
    await emotionStore.fetchStatistics()
  } catch (e) {
    console.warn('Failed to fetch statistics:', e)
  }
  try {
    await emotionStore.fetchVisualData()
  } catch (e) {
    console.warn('Failed to fetch visual data:', e)
  }
  emotionStore.connectWebSocket()
})

onUnmounted(() => {
  emotionStore.disconnectWebSocket()
})
</script>

<style lang="scss" scoped>
// ==================== Variables ====================
:root {
  --emotion-primary: #667eea;
  --emotion-secondary: #764ba2;
  --emotion-accent: #f6d365;
  --emotion-bg: #f0f2f5;
  --border-color: rgba(0, 0, 0, 0.08);
  --text-primary: #1a1a2e;
  --text-secondary: #4a4a6a;
  --text-muted: #8a8aaa;
  --bg-secondary: rgba(0, 0, 0, 0.03);
  --transition-normal: 0.3s ease;
  --transition-slow: 0.5s ease;
  --border-radius-sm: 12px;
  --border-radius-lg: 20px;
}

[data-theme='dark'] {
  --emotion-bg: #0d0d1a;
  --border-color: rgba(255, 255, 255, 0.08);
  --text-primary: #e8e8f0;
  --text-secondary: #a0a0c0;
  --text-muted: #6a6a8a;
  --bg-secondary: rgba(255, 255, 255, 0.04);
}

// ==================== Layout ====================
.dashboard-layout {
  display: flex;
  min-height: 100vh;
  background: var(--emotion-bg);
}

.page-container {
  flex: 1;
  margin-left: 260px;
  position: relative;
  min-height: 100vh;
}

.page-content {
  padding: 24px 28px;
  position: relative;
  z-index: 1;
  max-width: 1440px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding-top: 88px;
}

// ==================== Particles Background ====================
.dashboard__particles-bg {
  position: fixed;
  top: 0;
  left: 260px;
  right: 0;
  bottom: 0;
  z-index: 0;
  pointer-events: none;
  opacity: 0.4;
}

// ==================== Quick Links ====================
.quick-links {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  position: relative;
  z-index: 1;
}

.quick-link-card {
  flex: 1;
  cursor: pointer;
  border-radius: 14px;
  transition: all var(--transition-normal);
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  &:hover {
    transform: translateY(-4px);
    border-color: var(--emotion-primary);
    box-shadow: 0 8px 24px var(--emotion-shadow);
  }

  :deep(.el-card__body) {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 20px 16px;
    text-align: center;
  }
}

.quick-link-icon {
  font-size: 2.2rem;
  line-height: 1;
}

.quick-link-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--text-primary);
}

.quick-link-desc {
  font-size: 0.78rem;
  color: var(--text-muted);
}

@media (max-width: 480px) {
  .quick-links {
    flex-direction: column;
    gap: 12px;
  }
}

// ==================== Grids ====================
.dashboard__grid {
  display: grid;
  gap: 20px;
}

.dashboard__grid--top {
  grid-template-columns: 1fr 1fr;

  @media (max-width: 1024px) {
    grid-template-columns: 1fr;
  }
}

.dashboard__grid--mid {
  grid-template-columns: 1fr 1fr 1fr;

  @media (max-width: 1200px) {
    grid-template-columns: 1fr 1fr;
  }
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.dashboard__grid--bottom {
  grid-template-columns: 1fr 1fr 1fr;

  @media (max-width: 1200px) {
    grid-template-columns: 1fr 1fr;
  }
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

// ==================== Card Base ====================
.card {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-lg);
  padding: 20px;
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
  }
}

[data-theme='dark'] .card {
  background: rgba(20, 20, 40, 0.72);
  &:hover {
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.25);
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;

  h3 {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
  }
}

// ==================== Hero Card ====================
.hero-card {
  --hero-gradient: linear-gradient(135deg, #667eea, #764ba2);
  --hero-color: #667eea;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 16px;

  &__glow {
    position: absolute;
    top: -50%;
    right: -30%;
    width: 300px;
    height: 300px;
    border-radius: 50%;
    background: var(--hero-gradient);
    opacity: 0.08;
    filter: blur(60px);
    transition: background var(--transition-slow);
    pointer-events: none;
  }

  &__body {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    position: relative;
    z-index: 1;

    @media (max-width: 480px) {
      flex-direction: column;
      align-items: flex-start;
    }
  }

  &__emoji-section {
    display: flex;
    align-items: center;
    gap: 20px;
  }

  &__emoji-wrap {
    position: relative;
    width: 120px;
    height: 120px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__emoji {
    font-size: 5rem;
    line-height: 1;
    position: relative;
    z-index: 1;
  }

  &__pulse-ring {
    position: absolute;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    opacity: 0.15;
    animation: pulse-ring 2s ease-in-out infinite;
    transition: background var(--transition-slow);
  }

  &__text {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  &__title {
    font-size: 1.6rem;
    font-weight: 800;
    color: var(--text-primary);
    margin: 0;
    line-height: 1.2;
  }

  &__subtitle {
    font-size: 0.85rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1px;
  }

  &__confidence {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    flex-shrink: 0;
  }

  &__ring {
    position: relative;
    width: 80px;
    height: 80px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__ring-svg {
    width: 100%;
    height: 100%;
  }

  &__ring-fill {
    filter: drop-shadow(0 0 6px var(--hero-color));
    transition: stroke-dasharray 0.8s ease, stroke var(--transition-slow);
  }

  &__ring-value {
    position: absolute;
    font-size: 1rem;
    font-weight: 800;
    color: var(--hero-color);
    font-variant-numeric: tabular-nums;
    transition: color var(--transition-slow);
  }

  &__ring-label {
    font-size: 0.7rem;
    color: var(--text-muted);
  }

  &__stats {
    display: flex;
    gap: 16px;
    padding-top: 12px;
    border-top: 1px solid var(--border-color);
    position: relative;
    z-index: 1;
  }

  &__stat {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
  }

  &__stat-value {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
  }

  &__stat-label {
    font-size: 0.7rem;
    color: var(--text-muted);
  }
}

// ==================== Quick Text Card ====================
.quick-text-card {
  &__body {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__input {
    :deep(.el-textarea__inner) {
      background: var(--bg-secondary);
      border: 1px solid var(--border-color);
      border-radius: 10px;
      padding: 12px;
      font-size: 0.85rem;
      color: var(--text-primary);
      transition: border-color var(--transition-normal), box-shadow var(--transition-normal);
      resize: vertical;
      min-height: 80px;

      &:focus {
        border-color: var(--el-color-primary);
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
      }
    }

    :deep(.el-input__count) {
      background: transparent;
      color: var(--text-muted);
      font-size: 0.7rem;
    }
  }

  &__btn {
    align-self: flex-end;
    border-radius: 10px;
    padding: 8px 20px;
    font-weight: 600;
  }

  &__result {
    margin-top: 16px;
    padding: 16px;
    border-radius: 12px;
    background: var(--bg-secondary);
    border: 1px solid var(--border-color);
  }

  &__result-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
  }

  &__result-emoji {
    font-size: 2rem;
    line-height: 1;
  }

  &__result-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  &__result-name {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text-primary);
  }

  &__result-conf {
    font-size: 0.75rem;
    color: var(--text-muted);
  }

  &__result-bar-wrap {
    width: 80px;
    height: 6px;
    background: var(--border-color);
    border-radius: 3px;
    overflow: hidden;
    flex-shrink: 0;
  }

  &__result-bar {
    height: 100%;
    border-radius: 3px;
    transition: width 0.6s ease;
  }

  &__scores {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  &__score-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  &__score-label {
    width: 80px;
    font-size: 0.75rem;
    color: var(--text-secondary);
    flex-shrink: 0;
  }

  &__score-track {
    flex: 1;
    height: 5px;
    background: var(--border-color);
    border-radius: 3px;
    overflow: hidden;
  }

  &__score-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.6s ease;
  }

  &__score-value {
    width: 36px;
    text-align: right;
    font-size: 0.7rem;
    font-weight: 600;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
  }

  &__error {
    margin-top: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 12px;
    border-radius: 8px;
    background: rgba(255, 107, 107, 0.08);
    font-size: 0.8rem;
    color: #ff6b6b;
  }
}

// ==================== Camera Card ====================
.camera-card {
  &__feed {
    :deep(.camera-feed__viewport) {
      min-height: 220px;
      border-radius: 12px;
      overflow: hidden;
    }
  }

  &__link-tag {
    margin-left: auto;
    font-size: 10px;
    animation: link-pulse 2s ease-in-out infinite;
  }

  &__connection {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 12px;
    background: var(--bg-secondary);
    border-top: 1px solid var(--border-color);

    &-line {
      flex: 1;
      height: 2px;
      background: linear-gradient(90deg, var(--emotion-primary), transparent);
      position: relative;
      overflow: hidden;

      &::after {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.5), transparent);
        animation: connection-flow 2s linear infinite;
      }
    }

    &-text {
      font-size: 10px;
      color: var(--text-muted);
      white-space: nowrap;
    }
  }
}

@keyframes link-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

@keyframes connection-flow {
  0% { left: -100%; }
  100% { left: 200%; }
}

// ==================== Content Card ====================
.content-card {
  position: relative;

  :deep(.content-panel__header) {
    display: none;
  }

  &__badge {
    position: absolute;
    top: -8px;
    right: 16px;
    z-index: 10;
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 3px 10px;
    border-radius: 12px;
    background: linear-gradient(135deg, #f093fb, #f5576c);
    color: #fff;
    font-size: 11px;
    font-weight: 600;
    box-shadow: 0 2px 8px rgba(245, 87, 108, 0.3);
    animation: badge-float 3s ease-in-out infinite;

    &-icon {
      font-size: 12px;
    }

    &-text {
      font-size: 10px;
    }
  }
}

@keyframes badge-float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
}

// ==================== Radar Card ====================
.radar-card {
  &__chart {
    height: 280px;
    width: 100%;
  }
}

// ==================== Modality Card ====================
.modality-card {
  &__tag {
    font-size: 0.7rem;
    color: var(--text-muted);
    font-weight: 500;
    margin-left: auto;
  }

  &__list {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  &__item {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  &__item-header {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 1rem;
    flex-shrink: 0;

    &--face { background: linear-gradient(135deg, #667eea, #764ba2); }
    &--voice { background: linear-gradient(135deg, #f093fb, #f5576c); }
    &--text { background: linear-gradient(135deg, #4facfe, #00f2fe); }
  }

  &__item-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  &__item-name {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__item-emotion {
    font-size: 0.72rem;
    color: var(--text-muted);
  }

  &__item-value {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
  }

  &__bar {
    height: 5px;
    background: var(--border-color);
    border-radius: 3px;
    overflow: hidden;
  }

  &__bar-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.8s ease;

    &--face { background: linear-gradient(135deg, #667eea, #764ba2); }
    &--voice { background: linear-gradient(135deg, #f093fb, #f5576c); }
    &--text { background: linear-gradient(135deg, #4facfe, #00f2fe); }
  }
}

// ==================== Adaptive Card ====================
.adaptive-card {
  &__body {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__preview {
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    transition: all var(--transition-slow);
  }

  &__swatches {
    display: flex;
    gap: 8px;
  }

  &__swatch {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    transition: all var(--transition-normal);
    cursor: pointer;
    animation: swatch-pop 0.4s ease both;

    &:hover {
      transform: scale(1.18) translateY(-2px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
    }
  }

  &__recs {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  &__rec {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.82rem;
    color: var(--text-secondary);

    .el-icon {
      color: var(--emotion-primary);
      font-size: 1rem;
    }

    strong {
      color: var(--text-primary);
      font-weight: 600;
    }
  }
}

// ==================== Breathing Card ====================
.breathing-card {
  :deep(.breathing-guide__header) {
    display: none;
  }
}

// ==================== Timeline Card ====================
.timeline-card {
  &__header-right {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__count {
    font-size: 0.75rem;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
  }

  &__chart {
    width: 100%;
  }

  &__empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 40px 20px;
    color: var(--text-muted);

    .el-icon {
      color: var(--text-muted);
      opacity: 0.5;
    }

    p {
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--text-secondary);
      margin: 0;
    }

    span {
      font-size: 0.8rem;
    }
  }
}

// ==================== Color Wall Card ====================
.color-wall-card {
  &__subtitle {
    font-size: 0.75rem;
    color: var(--text-muted);
    margin-left: auto;
  }

  &__grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
    gap: 12px;
  }

  &__item {
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    cursor: pointer;
    transition: all var(--transition-normal);
    border: 2px solid transparent;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
    }

    &--active {
      border-color: var(--card-color);
      box-shadow: 0 0 24px var(--card-color);

      &:hover {
        box-shadow: 0 0 32px var(--card-color);
      }
    }
  }

  &__item-bg {
    position: absolute;
    inset: 0;
    background: var(--card-gradient);
    opacity: 0.88;
    transition: opacity var(--transition-normal);
  }

  &__item:hover &__item-bg {
    opacity: 1;
  }

  &__item-content {
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 22px 12px;
    color: #fff;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.25);
  }

  &__item-emoji {
    font-size: 2rem;
    line-height: 1;
  }

  &__item-name {
    font-size: 0.85rem;
    font-weight: 600;
  }

  &__item-active {
    position: absolute;
    top: 6px;
    right: 6px;
    z-index: 2;
    background: rgba(255, 255, 255, 0.92);
    border-radius: 50%;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--card-color);
    font-size: 0.8rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }
}

// ==================== Animations ====================
@keyframes pulse-ring {
  0%, 100% { transform: scale(1); opacity: 0.15; }
  50% { transform: scale(1.1); opacity: 0.08; }
}

@keyframes swatch-pop {
  0% { transform: scale(0); opacity: 0; }
  60% { transform: scale(1.1); }
  100% { transform: scale(1); opacity: 1; }
}

// Emoji animations
.emoji-bounce {
  animation: emoji-bounce 1.8s ease-in-out infinite;
}
.emoji-float {
  animation: emoji-float 2.8s ease-in-out infinite;
}
.emoji-shake {
  animation: emoji-shake 0.5s ease-in-out infinite;
}
.emoji-tremble {
  animation: emoji-tremble 0.3s ease-in-out infinite;
}
.emoji-pop {
  animation: emoji-pop 1.2s ease-out infinite;
}

@keyframes emoji-bounce {
  0%, 100% { transform: translateY(0) scale(1); }
  30% { transform: translateY(-16px) scale(1.1); }
  50% { transform: translateY(-6px) scale(1.05); }
  70% { transform: translateY(-12px) scale(1.08); }
}

@keyframes emoji-float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

@keyframes emoji-shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-4px) rotate(-3deg); }
  75% { transform: translateX(4px) rotate(3deg); }
}

@keyframes emoji-tremble {
  0%, 100% { transform: translate(0, 0); }
  25% { transform: translate(-2px, -1px); }
  50% { transform: translate(2px, 1px); }
  75% { transform: translate(-1px, 2px); }
}

@keyframes emoji-pop {
  0% { transform: scale(1); }
  10% { transform: scale(1.3); }
  20% { transform: scale(0.9); }
  30% { transform: scale(1.1); }
  40% { transform: scale(1); }
  100% { transform: scale(1); }
}

// ==================== Fade Slide Transition ====================
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}
.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

// ==================== Scrollbar ====================
.page-content {
  &::-webkit-scrollbar { width: 6px; }
  &::-webkit-scrollbar-track { background: transparent; }
  &::-webkit-scrollbar-thumb {
    background: var(--text-muted);
    border-radius: 3px;
    opacity: 0.5;
  }
}

// ==================== Responsive ====================
@media (max-width: 768px) {
  .page-content {
    padding: 16px;
    padding-top: 80px;
  }

  .dashboard__grid--top,
  .dashboard__grid--mid,
  .dashboard__grid--bottom {
    grid-template-columns: 1fr;
  }

  .hero-card__emoji {
    font-size: 3.5rem;
  }

  .hero-card__title {
    font-size: 1.2rem;
  }

  .color-wall-card__grid {
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  }
}

@media (max-width: 480px) {
  .color-wall-card__grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .hero-card__body {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 1024px) {
  .page-container {
    margin-left: 0;
  }
  .dashboard__particles-bg {
    left: 0;
  }
}
</style>
