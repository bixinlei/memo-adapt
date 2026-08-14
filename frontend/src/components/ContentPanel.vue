<template>
  <div class="content-panel" :style="{ '--panel-accent': accentColor }">
    <!-- Header -->
    <div class="content-panel__header">
      <div class="content-panel__header-left">
        <el-icon :size="20"><Reading /></el-icon>
        <span></span>
      </div>
      <div class="content-panel__header-right">
        <transition name="content-updating">
          <span v-if="isUpdating" class="content-panel__updating">
            <span class="content-panel__updating-dot"></span>
            ...
          </span>
        </transition>
        <el-tag v-if="currentEmotion" :color="accentColor" effect="dark" size="small">
          {{ currentEmotionInfo?.emoji }} {{ currentEmotionInfo?.label }}
        </el-tag>
        <el-button size="small" circle :icon="'Refresh'" text @click="refreshContent" :loading="loading" />
        <el-tag v-if="isCameraBased" size="small" type="success" effect="plain" class="content-panel__camera-tag">
          📷 
        </el-tag>
      </div>
    </div>

    <!-- Tab navigation -->
    <div class="content-panel__tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="content-panel__tab"
        :class="{ 'content-panel__tab--active': activeTab === tab.key }"
        @click="activeTab = tab.key"
      >
        <el-icon :size="16">
          <component :is="tab.icon" />
        </el-icon>
        <span>{{ tab.label }}</span>
      </button>
    </div>

    <!-- Loading skeleton with updating animation -->
    <div v-if="loading" class="content-panel__skeleton">
      <div v-for="n in 3" :key="n" class="content-panel__skeleton-item" :style="{ animationDelay: `${n * 0.1}s` }">
        <div class="content-panel__skeleton-icon skeleton" />
        <div class="content-panel__skeleton-lines">
          <div class="content-panel__skeleton-line skeleton" style="width: 80%" />
          <div class="content-panel__skeleton-line skeleton" style="width: 55%" />
          <div class="content-panel__skeleton-line skeleton" style="width: 40%" />
        </div>
      </div>
    </div>

    <!-- Empty state -->
    <div v-else-if="!currentContent" class="content-panel__empty">
      <el-icon :size="40"><Warning /></el-icon>
      <p></p>
      <span></span>
    </div>

    <!-- Content area with transition -->
    <transition name="content-slide" mode="out-in">
      <div v-if="!loading && currentContent" :key="`${activeTab}-${emotionKey}-${contentVersion}`" class="content-panel__body custom-scrollbar">

        <!-- ========== QUOTES TAB ========== -->
        <div v-if="activeTab === 'quote'" class="content-panel__quotes">
          <div
            v-for="(quote, index) in currentContent.quotes || currentContent"
            :key="index"
            class="content-panel__quote-card glass-card"
            :style="{ animationDelay: `${index * 0.1}s`, '--quote-intensity': quote.intensity || intensityValue }"
          >
            <div class="content-panel__quote-mark">"</div>
            <p class="content-panel__quote-text">
              {{ quote.text || quote }}
            </p>
            <div class="content-panel__quote-footer">
              <span class="content-panel__quote-author">— {{ quote.author || '' }}</span>
              <div class="content-panel__quote-tags">
                <el-tag
                  v-for="tag in (quote.tags || [])"
                  :key="tag"
                  size="small"
                  effect="plain"
                  :style="{ color: accentColor, borderColor: accentColor + '40' }"
                >
                  #{{ tag }}
                </el-tag>
                <span v-if="quote.intensity" class="content-panel__quote-intensity">
                  <span class="content-panel__quote-intensity-bar" :style="{ width: quote.intensity * 100 + '%' }"></span>
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- ========== MUSIC TAB ========== -->
        <div v-if="activeTab === 'music'" class="content-panel__music">
          <div
            v-for="(track, index) in currentContent.music || currentContent"
            :key="index"
            class="content-panel__music-card"
            :style="{ animationDelay: `${index * 0.08}s` }"
            @click="playTrack(track)"
          >
            <!-- Album art placeholder -->
            <div class="content-panel__music-art" :style="{ background: track.color || accentColor }">
              <span class="content-panel__music-emoji">{{ track.emoji || track.genre?.[0] || '🎵' }}</span>
              <div class="content-panel__music-grooves" />
              <!-- Intensity indicator -->
              <div v-if="track.intensity" class="content-panel__music-intensity" :style="{ width: track.intensity * 100 + '%' }"></div>
            </div>

            <div class="content-panel__music-info">
              <h4 class="content-panel__music-title">{{ track.title || track.name || '' }}</h4>
              <p class="content-panel__music-artist">{{ track.artist || '' }}</p>
              <div class="content-panel__music-meta">
                <span v-if="track.genre" class="content-panel__music-genre">
                  <el-icon :size="12"><Headset /></el-icon>
                  {{ track.genre }}
                </span>
                <span v-if="track.bpm" class="content-panel__music-bpm">
                  <el-icon :size="12"><Timer /></el-icon>
                  {{ track.bpm }} BPM
                </span>
                <span v-if="track.duration" class="content-panel__music-duration">
                  {{ formatDuration(track.duration) }}
                </span>
                <span v-if="track.intensity" class="content-panel__music-intensity-label">
                  : {{ Math.round(track.intensity * 100) }}%
                </span>
              </div>
            </div>

            <div class="content-panel__music-action">
              <el-button circle :icon="'VideoPlay'" size="small" :style="{ color: accentColor }" text />
            </div>

            <div v-if="playingTrackId === track.id" class="content-panel__music-equalizer">
              <span /><span /><span /><span />
            </div>
          </div>

          <div v-if="currentContent.genres" class="content-panel__genre-board">
            <span class="content-panel__genre-title"></span>
            <div class="content-panel__genre-chips">
              <span
                v-for="genre in currentContent.genres"
                :key="genre"
                class="content-panel__genre-chip"
                :style="{
                  background: accentColor + '15',
                  borderColor: accentColor + '30',
                  color: accentColor
                }"
              >
                {{ genre }}
              </span>
            </div>
          </div>
        </div>

        <!-- ========== ACTIVITIES TAB ========== -->
        <div v-if="activeTab === 'activities'" class="content-panel__activities">
          <div
            v-for="(activity, index) in currentContent.activities || currentContent"
            :key="index"
            class="content-panel__activity-card"
            :style="{ animationDelay: `${index * 0.08}s` }"
          >
            <div class="content-panel__activity-number" :style="{ background: accentColor }">
              {{ String(index + 1).padStart(2, '0') }}
            </div>
            <div class="content-panel__activity-icon-wrap" :style="{ background: accentColor + '15' }">
              <span class="content-panel__activity-icon">{{ activity.icon || activity.emoji || '✨' }}</span>
            </div>
            <div class="content-panel__activity-info">
              <h4 class="content-panel__activity-title">{{ activity.title || activity.name || '' }}</h4>
              <p class="content-panel__activity-desc">{{ activity.description || activity.desc || '' }}</p>
              <div v-if="activity.duration || activity.benefit || activity.steps" class="content-panel__activity-tags">
                <span v-if="activity.duration" class="content-panel__activity-tag">
                  <el-icon :size="12"><Timer /></el-icon>
                  {{ activity.duration }}
                </span>
                <span v-if="activity.benefit" class="content-panel__activity-tag">
                  <el-icon :size="12"><Select /></el-icon>
                  {{ activity.benefit }}
                </span>
                <span v-if="activity.steps" class="content-panel__activity-tag">
                  <el-icon :size="12"><List /></el-icon>
                  {{ activity.steps }} 
                </span>
              </div>
            </div>
            <el-button
              class="content-panel__activity-btn"
              :icon="'ArrowRight'"
              circle
              size="small"
              :style="{ color: accentColor }"
              text
              @click="startActivity(activity)"
            />
          </div>
        </div>

      </div>
    </transition>

    <!-- Footer -->
    <div class="content-panel__footer">
      <span class="content-panel__footer-text">
        {{ loading ? '...' : dataSource }}
      </span>
      <button v-if="!loading && currentContent" class="content-panel__footer-refresh" @click="refreshContent">
        <el-icon :size="12"><Refresh /></el-icon>
        
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useEmotionStore } from '@/stores/emotion'
import { emotionAPI } from '@/api'

// ===== Typewriter Sub-Component =====
// Typewriter component removed - using inline display

const props = defineProps({
  emotion: {
    type: String,
    default: null
  },
  cameraActive: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['content-loaded', 'play-track', 'start-activity'])

const emotionStore = useEmotionStore()

// Tabs
const tabs = [
  { key: 'quote', label: '', icon: 'ChatDotSquare' },
  { key: 'music', label: '', icon: 'Headset' },
  { key: 'activities', label: '', icon: 'TrendCharts' }
]

// State
const activeTab = ref('quote')
const loading = ref(false)
const isUpdating = ref(false)
const contentCache = ref({})
const currentContent = ref(null)
const playingTrackId = ref(null)
const fetchError = ref(false)
const contentVersion = ref(0)
const isCameraBased = ref(false)
const lastEmotion = ref(null)

// Computed
const currentEmotion = computed(() => props.emotion || emotionStore.currentEmotion)
const currentEmotionInfo = computed(() => emotionStore.currentEmotionInfo)
const emotionKey = computed(() => currentEmotion.value || 'neutral')

const intensityValue = computed(() => {
  return emotionStore.confidence || 0.5
})

const accentColor = computed(() => {
  return currentEmotionInfo.value?.color || '#667eea'
})

const dataSource = computed(() => {
  if (fetchError.value) return '，'
  if (currentContent.value) {
    const count = getContentCount()
    const src = isCameraBased.value ? '[摄像头]' : '[情绪]'
    return `共 ${count}  · ${intensityLabel.value} ${src}`
  }
  return ''
})

const intensityLabel = computed(() => {
  const v = intensityValue.value
  if (v >= 0.8) return '💪 '
  if (v >= 0.6) return '🔥 '
  if (v >= 0.4) return '🌤 '
  if (v >= 0.2) return '🌱 '
  return '☁️ '
})

function getContentCount() {
  if (!currentContent.value) return 0
  if (activeTab.value === 'quote') return currentContent.value.quotes?.length || 0
  if (activeTab.value === 'music') return currentContent.value.music?.length || 0
  if (activeTab.value === 'activities') return currentContent.value.activities?.length || 0
  return 0
}

// ===== Data Fetching =====
async function fetchContent() {
  if (!currentEmotion.value) return

  const emo = currentEmotion.value

  // Check cache (unless forced refresh)
  if (contentCache.value[emo] && !loading.value) {
    currentContent.value = contentCache.value[emo]
    emit('content-loaded', { emotion: emo, content: currentContent.value })
    return
  }

  loading.value = true
  fetchError.value = false

  try {
    const res = await emotionAPI.getVisualData(emo)
    const data = res.data

    const content = {
      quotes: data.quotes || data.sayings || [],
      music: data.music || data.songs || [],
      activities: data.activities || data.actions || [],
      genres: data.genres || []
    }

    contentCache.value[emo] = content
    currentContent.value = content
    emit('content-loaded', { emotion: emo, content })
  } catch (err) {
    console.error('Failed to fetch emotion content:', err)
    fetchError.value = true
    currentContent.value = getFallbackContent(emo)
  } finally {
    loading.value = false
    isUpdating.value = false
  }
}

function getFallbackContent(emotion) {
  const intensity = intensityValue.value

  const fallbacks = {
    happy: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.7 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.8 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.9 },
      ],
      music: [
        { title: 'Happy', artist: 'Pharrell Williams', genre: 'Pop', bpm: 120, emoji: '🎶', intensity: 0.9, duration: 234, id: 'h1' },
        { title: 'Walking on Sunshine', artist: 'Katrina & The Waves', genre: 'Pop Rock', bpm: 115, emoji: '☀️', intensity: 0.8, duration: 198, id: 'h2' },
        { title: 'Uptown Funk', artist: 'Bruno Mars', genre: 'Funk', bpm: 115, emoji: '🕺', intensity: 0.85, duration: 270, id: 'h3' },
      ],
      activities: [
        { title: '', description: '15，', duration: '15min', benefit: '', icon: '🌳', steps: 3 },
        { title: '', description: '，', duration: '10min', benefit: '', icon: '💃', steps: 2 },
        { title: '', description: '', duration: '5min', benefit: '', icon: '💌', steps: 2 },
      ],
      genres: ['Pop', 'Funk', 'Disco', 'Dance']
    },
    sad: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.6 },
        { text: '，，。', author: '', tags: ['', ''], intensity: 0.5 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.7 },
      ],
      music: [
        { title: 'Someone Like You', artist: 'Adele', genre: 'Pop', bpm: 67, emoji: '🎹', intensity: 0.6, duration: 285, id: 's1' },
        { title: 'Fix You', artist: 'Coldplay', genre: 'Alternative', bpm: 80, emoji: '✨', intensity: 0.5, duration: 275, id: 's2' },
        { title: 'Hurt', artist: 'Johnny Cash', genre: 'Country', bpm: 60, emoji: '🎸', intensity: 0.4, duration: 216, id: 's3' },
      ],
      activities: [
        { title: '', description: '，，', duration: '20min', benefit: '', icon: '📝', steps: 4 },
        { title: '', description: '，，', duration: '10min', benefit: '', icon: '🍵', steps: 3 },
        { title: '', description: '，', duration: '15min', benefit: '', icon: '🚿', steps: 2 },
      ],
      genres: ['Classical', 'Acoustic', 'Blues', 'Soul']
    },
    angry: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.8 },
        { text: '，；，。', author: '·', tags: ['', ''], intensity: 0.9 },
        { text: '，，。', author: '', tags: ['', ''], intensity: 0.7 },
      ],
      music: [
        { title: 'Radioactive', artist: 'Imagine Dragons', genre: 'Rock', bpm: 136, emoji: '⚡', intensity: 0.9, duration: 187, id: 'a1' },
        { title: 'Break Stuff', artist: 'Limp Bizkit', genre: 'Nu Metal', bpm: 110, emoji: '💥', intensity: 0.85, duration: 167, id: 'a2' },
        { title: 'Enter Sandman', artist: 'Metallica', genre: 'Metal', bpm: 124, emoji: '🎸', intensity: 0.8, duration: 332, id: 'a3' },
      ],
      activities: [
        { title: '4-7-8', description: '4秒 → 7秒 → 8秒，', duration: '5min', benefit: '', icon: '🫁', steps: 3 },
        { title: '', description: '++30秒，', duration: '20min', benefit: '', icon: '🏃', steps: 4 },
        { title: '', description: '，', duration: '10min', benefit: '', icon: '🧘', steps: 3 },
      ],
      genres: ['Rock', 'Metal', 'EDM', 'Punk']
    },
    neutral: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.5 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.6 },
        { text: '，，。', author: '', tags: ['', ''], intensity: 0.4 },
      ],
      music: [
        { title: 'Weightless', artist: 'Marconi Union', genre: 'Ambient', bpm: 60, emoji: '🌊', intensity: 0.3, duration: 480, id: 'n1' },
        { title: 'Clair de Lune', artist: 'Debussy', genre: 'Classical', bpm: 50, emoji: '🌙', intensity: 0.2, duration: 312, id: 'n2' },
        { title: 'River Flows in You', artist: 'Yiruma', genre: 'Classical', bpm: 70, emoji: '🎹', intensity: 0.4, duration: 210, id: 'n3' },
      ],
      activities: [
        { title: '', description: '5，，', duration: '5min', benefit: '', icon: '🧘', steps: 3 },
        { title: '', description: '，，', duration: '30min', benefit: '', icon: '📖', steps: 2 },
        { title: '', description: '，', duration: '15min', benefit: '', icon: '🚶', steps: 2 },
      ],
      genres: ['Ambient', 'Classical', 'Jazz', 'Lo-fi']
    },
    fear: {
      quotes: [
        { text: '，。', author: '·', tags: ['', ''], intensity: 0.8 },
        { text: '。', author: '·', tags: ['', ''], intensity: 0.9 },
        { text: '，。', author: '·', tags: ['', ''], intensity: 0.7 },
      ],
      music: [
        { title: 'Brave', artist: 'Sara Bareilles', genre: 'Pop', bpm: 96, emoji: '💪', intensity: 0.7, duration: 222, id: 'f1' },
        { title: 'Stronger', artist: 'Kanye West', genre: 'Hip-Hop', bpm: 104, emoji: '🔥', intensity: 0.8, duration: 312, id: 'f2' },
        { title: 'Unstoppable', artist: 'Sia', genre: 'Pop', bpm: 88, emoji: '🌟', intensity: 0.75, duration: 217, id: 'f3' },
      ],
      activities: [
        { title: '', description: '，，""', duration: '3min', benefit: '', icon: '🤗', steps: 3 },
        { title: '', description: '，', duration: '10min', benefit: '', icon: '💬', steps: 4 },
        { title: '', description: '', duration: '15min', benefit: '', icon: '😌', steps: 5 },
      ],
      genres: ['Ambient', 'Classical', 'Lo-fi', 'Meditation']
    },
    surprise: {
      quotes: [
        { text: '。', author: '', tags: ['', ''], intensity: 0.7 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.8 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.6 },
      ],
      music: [
        { title: 'Get Lucky', artist: 'Daft Punk', genre: 'Funk', bpm: 116, emoji: '🎧', intensity: 0.8, duration: 369, id: 'su1' },
        { title: 'Treasure', artist: 'Bruno Mars', genre: 'Funk', bpm: 116, emoji: '💎', intensity: 0.75, duration: 178, id: 'su2' },
        { title: "CAN'T STOP THE FEELING!", artist: 'Justin Timberlake', genre: 'Pop', bpm: 113, emoji: '🕺', intensity: 0.85, duration: 236, id: 'su3' },
      ],
      activities: [
        { title: '', description: '——、', duration: '15min', benefit: '', icon: '🎯', steps: 2 },
        { title: '', description: '，', duration: '5min', benefit: '', icon: '📸', steps: 2 },
        { title: '', description: '，', duration: '5min', benefit: '', icon: '📤', steps: 2 },
      ],
      genres: ['Funk', 'Pop', 'Dance', 'Electronic']
    },
    disgust: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.6 },
        { text: '，，。', author: '', tags: ['', ''], intensity: 0.7 },
        { text: '。', author: '', tags: ['', ''], intensity: 0.5 },
      ],
      music: [
        { title: 'Let It Go', artist: 'James Bay', genre: 'Indie', bpm: 78, emoji: '🍃', intensity: 0.5, duration: 258, id: 'd1' },
        { title: 'Clean', artist: 'Taylor Swift', genre: 'Pop', bpm: 84, emoji: '🌊', intensity: 0.4, duration: 251, id: 'd2' },
        { title: 'Float On', artist: 'Modest Mouse', genre: 'Indie', bpm: 96, emoji: '🎈', intensity: 0.6, duration: 208, id: 'd3' },
      ],
      activities: [
        { title: '', description: '——、，', duration: '20min', benefit: '', icon: '🧹', steps: 4 },
        { title: '', description: '，；，', duration: '5min', benefit: '', icon: '🫁', steps: 3 },
        { title: '', description: '，', duration: '10min', benefit: '', icon: '🔄', steps: 3 },
      ],
      genres: ['Indie', 'Alternative', 'Lo-fi', 'Acoustic']
    },
    anxious: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.8 },
        { text: '99%。', author: '', tags: ['', ''], intensity: 0.7 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.9 },
      ],
      music: [
        { title: 'Weightless', artist: 'Marconi Union', genre: 'Ambient', bpm: 60, emoji: '🌊', intensity: 0.3, duration: 480, id: 'an1' },
        { title: 'Gymnopédie No.1', artist: 'Erik Satie', genre: 'Classical', bpm: 40, emoji: '🎹', intensity: 0.2, duration: 200, id: 'an2' },
        { title: 'Pure Shores', artist: 'All Saints', genre: 'Trip-Hop', bpm: 84, emoji: '🏖️', intensity: 0.4, duration: 268, id: 'an3' },
      ],
      activities: [
        { title: '5-4-3-2-1', description: '看5→摸4样→听3→闻2→尝1', duration: '5min', benefit: '', icon: '👁️', steps: 5 },
        { title: '', description: '4秒→4秒→4秒→4秒，', duration: '5min', benefit: '', icon: '🟦', steps: 4 },
        { title: '', description: '，', duration: '15min', benefit: '', icon: '📋', steps: 4 },
      ],
      genres: ['Ambient', 'Classical', 'Nature Sounds', 'Meditation']
    },
    calm: {
      quotes: [
        { text: '，。', author: '', tags: ['', ''], intensity: 0.5 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.4 },
        { text: '，。', author: '', tags: ['', ''], intensity: 0.6 },
      ],
      music: [
        { title: 'Clair de Lune', artist: 'Debussy', genre: 'Classical', bpm: 50, emoji: '🌙', intensity: 0.2, duration: 312, id: 'c1' },
        { title: 'Sunset Lover', artist: 'Petit Biscuit', genre: 'Electronic', bpm: 85, emoji: '🌅', intensity: 0.3, duration: 238, id: 'c2' },
        { title: 'Nocturne Op.9 No.2', artist: 'Chopin', genre: 'Classical', bpm: 45, emoji: '🎻', intensity: 0.15, duration: 277, id: 'c3' },
      ],
      activities: [
        { title: '', description: '，，，', duration: '15min', benefit: '', icon: '🍵', steps: 4 },
        { title: '', description: '，，', duration: '20min', benefit: '', icon: '🎨', steps: 2 },
        { title: '', description: '，', duration: '20min', benefit: '', icon: '🧘', steps: 5 },
      ],
      genres: ['Classical', 'Ambient', 'Jazz', 'Nature']
    }
  }

  return fallbacks[emotion] || fallbacks.neutral
}

// ===== Actions =====

function formatDuration(seconds) {
  if (!seconds) return ''
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${m}:${String(s).padStart(2, '0')}`
}

function playTrack(track) {
  playingTrackId.value = track.id || track.title
  emit('play-track', track)
  setTimeout(() => {
    if (playingTrackId.value === (track.id || track.title)) {
      playingTrackId.value = null
    }
  }, 3000)
}

function startActivity(activity) {
  emit('start-activity', activity)
  ElMessage.success(`：${activity.title || activity.name}`)
}

function refreshContent() {
  const emo = currentEmotion.value
  if (emo && contentCache.value[emo]) {
    delete contentCache.value[emo]
  }
  isCameraBased.value = false
  contentVersion.value++
  fetchContent()
}

// ===== Watchers =====
watch(() => currentEmotion.value, (newEmo, oldEmo) => {
  if (newEmo && newEmo !== oldEmo) {
    // Detect if emotion came from camera
    if (props.cameraActive) {
      isCameraBased.value = true
    }

    // Show updating animation
    isUpdating.value = true
    contentVersion.value++

    // Fetch new content with slight delay for animation
    setTimeout(() => {
      currentContent.value = null
      fetchContent()
    }, 400)
  }
}, { immediate: true })

watch(activeTab, () => {
  playingTrackId.value = null
})

// Watch emotionStore changes too
watch(() => emotionStore.currentEmotion, (newEmo) => {
  if (newEmo && !props.emotion && newEmo !== lastEmotion.value) {
    isCameraBased.value = true
    isUpdating.value = true
    contentVersion.value++
    setTimeout(() => {
      currentContent.value = null
      fetchContent()
    }, 400)
  }
  lastEmotion.value = newEmo
})
</script>

<style lang="scss" scoped>
.content-panel {
  background: var(--bg-card);
  border-radius: var(--border-radius-lg);
  border: 1px solid var(--border-color);
  overflow: hidden;
  backdrop-filter: blur(10px);
  transition: all var(--transition-normal);

  &:hover {
    box-shadow: var(--shadow-md);
    border-color: var(--panel-accent);
  }

  &__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border-color);
    flex-wrap: wrap;
    gap: 8px;
  }

  &__header-left {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__header-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  &__camera-tag {
    font-size: 11px;
  }

  &__updating {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: var(--panel-accent);
    font-weight: 500;

    &-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--panel-accent);
      animation: updating-pulse 0.8s ease-in-out infinite;
    }
  }

  @keyframes updating-pulse {
    0%, 100% { opacity: 0.3; transform: scale(0.8); }
    50% { opacity: 1; transform: scale(1.2); }
  }

  &__tabs {
    display: flex;
    gap: 4px;
    padding: 8px 16px;
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);
  }

  &__tab {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 8px 12px;
    border: none;
    border-radius: var(--border-radius-sm);
    background: transparent;
    cursor: pointer;
    font-size: 0.85rem;
    font-weight: 500;
    color: var(--text-muted);
    transition: all var(--transition-fast);

    &:hover {
      background: var(--bg-glass-hover);
      color: var(--text-secondary);
    }

    &--active {
      background: var(--emotion-light);
      color: var(--emotion-primary);
      font-weight: 600;

      .el-icon {
        color: var(--emotion-primary);
      }
    }
  }

  &__body {
    max-height: 480px;
    overflow-y: auto;
    padding: 16px;
  }

  // Skeleton
  &__skeleton {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__skeleton-item {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    animation: skeleton-fade 0.5s ease both;
  }

  &__skeleton-icon {
    width: 40px;
    height: 40px;
    border-radius: var(--border-radius-sm);
    flex-shrink: 0;
  }

  &__skeleton-lines {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding-top: 4px;
  }

  &__skeleton-line {
    height: 12px;
    border-radius: 4px;
  }

  @keyframes skeleton-fade {
    0% { opacity: 0; transform: translateY(8px); }
    100% { opacity: 1; transform: translateY(0); }
  }

  // Empty
  &__empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    color: var(--text-muted);

    p {
      font-size: 1rem;
      font-weight: 500;
      margin-top: 12px;
    }

    span {
      font-size: 0.85rem;
      margin-top: 4px;
    }
  }

  // Quote Cards
  &__quotes {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  &__quote-card {
    padding: 20px;
    border-radius: var(--border-radius-md);
    background: var(--bg-glass);
    border: 1px solid var(--border-color);
    position: relative;
    animation: fadeInUp 0.5s ease both;
    transition: all var(--transition-normal);

    &:hover {
      border-color: var(--panel-accent);
      box-shadow: var(--shadow-sm);
      transform: translateY(-2px);
    }
  }

  &__quote-mark {
    position: absolute;
    top: 8px;
    left: 12px;
    font-size: 2.5rem;
    font-weight: 700;
    color: var(--panel-accent);
    opacity: 0.15;
    line-height: 1;
    font-family: Georgia, serif;
  }

  &__quote-text {
    font-size: 0.95rem;
    line-height: 1.7;
    color: var(--text-primary);
    font-style: italic;
    margin-bottom: 12px;
    position: relative;
    z-index: 1;
  }

  &__quote-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }

  &__quote-author {
    font-size: 0.8rem;
    color: var(--text-muted);
    font-weight: 500;
  }

  &__quote-tags {
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
    align-items: center;
  }

  &__quote-intensity {
    width: 40px;
    height: 4px;
    background: var(--border-color);
    border-radius: 2px;
    overflow: hidden;
    display: inline-block;

    &-bar {
      height: 100%;
      background: var(--panel-accent);
      border-radius: 2px;
      transition: width 0.5s ease;
    }
  }

  // Music Cards
  &__music {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  &__music-card {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px;
    border-radius: var(--border-radius-md);
    background: var(--bg-glass);
    border: 1px solid var(--border-color);
    cursor: pointer;
    transition: all var(--transition-normal);
    animation: fadeInUp 0.5s ease both;
    position: relative;
    overflow: hidden;

    &:hover {
      border-color: var(--panel-accent);
      background: var(--bg-glass-hover);
      transform: translateX(4px);
    }
  }

  &__music-art {
    width: 56px;
    height: 56px;
    border-radius: var(--border-radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    position: relative;
    overflow: hidden;
  }

  &__music-emoji {
    font-size: 1.5rem;
    position: relative;
    z-index: 1;
    filter: drop-shadow(0 1px 2px rgba(0,0,0,0.2));
  }

  &__music-grooves {
    position: absolute;
    inset: 0;
    background: repeating-conic-gradient(
      transparent 0deg,
      rgba(255,255,255,0.08) 10deg,
      transparent 20deg
    );
    animation: spin-slow 8s linear infinite;
  }

  &__music-intensity {
    position: absolute;
    bottom: 0;
    left: 0;
    height: 3px;
    background: rgba(255,255,255,0.5);
    border-radius: 0 2px 0 0;
  }

  &__music-info {
    flex: 1;
    min-width: 0;
  }

  &__music-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  &__music-artist {
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 4px;
  }

  &__music-meta {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.7rem;
    color: var(--text-muted);
    flex-wrap: wrap;

    span {
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
  }

  &__music-intensity-label {
    background: var(--panel-accent);
    color: #fff;
    padding: 1px 6px;
    border-radius: 4px;
    font-weight: 600;
  }

  &__music-action {
    flex-shrink: 0;
  }

  &__music-equalizer {
    position: absolute;
    right: 16px;
    bottom: 8px;
    display: flex;
    align-items: flex-end;
    gap: 2px;
    height: 16px;

    span {
      width: 3px;
      background: var(--panel-accent);
      border-radius: 2px;
      animation: equalizer 0.8s ease-in-out infinite alternate;

      &:nth-child(1) { height: 6px; animation-delay: 0s; }
      &:nth-child(2) { height: 12px; animation-delay: 0.2s; }
      &:nth-child(3) { height: 8px; animation-delay: 0.4s; }
      &:nth-child(4) { height: 14px; animation-delay: 0.1s; }
    }
  }

  // Genre Board
  &__genre-board {
    margin-top: 12px;
    padding: 16px;
    border-radius: var(--border-radius-md);
    background: var(--bg-secondary);
    border: 1px solid var(--border-color);
  }

  &__genre-title {
    display: block;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: 10px;
  }

  &__genre-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  &__genre-chip {
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 500;
    border: 1px solid;
    transition: all var(--transition-fast);

    &:hover {
      transform: scale(1.05);
    }
  }

  // Activity Cards
  &__activities {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  &__activity-card {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 14px;
    border-radius: var(--border-radius-md);
    background: var(--bg-glass);
    border: 1px solid var(--border-color);
    transition: all var(--transition-normal);
    animation: fadeInUp 0.5s ease both;
    position: relative;

    &:hover {
      border-color: var(--panel-accent);
      box-shadow: var(--shadow-sm);
      transform: translateX(4px);
    }
  }

  &__activity-number {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.7rem;
    font-weight: 700;
    color: #fff;
    flex-shrink: 0;
  }

  &__activity-icon-wrap {
    width: 40px;
    height: 40px;
    border-radius: var(--border-radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__activity-icon {
    font-size: 1.3rem;
  }

  &__activity-info {
    flex: 1;
    min-width: 0;
  }

  &__activity-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 2px;
  }

  &__activity-desc {
    font-size: 0.8rem;
    color: var(--text-muted);
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  &__activity-tags {
    display: flex;
    gap: 8px;
    margin-top: 4px;
    flex-wrap: wrap;
  }

  &__activity-tag {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    font-size: 0.7rem;
    color: var(--text-muted);
    background: var(--bg-glass);
    padding: 2px 8px;
    border-radius: 4px;
  }

  &__activity-btn {
    flex-shrink: 0;
  }

  // Footer
  &__footer {
    padding: 10px 16px;
    border-top: 1px solid var(--border-color);
    background: var(--bg-secondary);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__footer-text {
    font-size: 0.75rem;
    color: var(--text-muted);
  }

  &__footer-refresh {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 0.7rem;
    color: var(--panel-accent);
    background: none;
    border: none;
    cursor: pointer;
    padding: 2px 8px;
    border-radius: 4px;
    transition: all var(--transition-fast);

    &:hover {
      background: var(--panel-accent) + '15';
    }
  }
}

// Typewriter
.typewriter-cursor {
  display: inline-block;
  color: var(--panel-accent);
  animation: blink 0.8s step-end infinite;
  font-weight: 100;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

// Equalizer
@keyframes equalizer {
  0% { height: 4px; }
  100% { height: 16px; }
}

// Content Slide
.content-slide-enter-active {
  animation: fadeInUp 0.4s ease;
}
.content-slide-leave-active {
  animation: fadeInUp 0.3s ease reverse;
}

// Updating transition
.content-updating-enter-active,
.content-updating-leave-active {
  transition: all 0.3s ease;
}
.content-updating-enter-from,
.content-updating-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@keyframes spin-slow {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes fadeInUp {
  0% { opacity: 0; transform: translateY(12px); }
  100% { opacity: 1; transform: translateY(0); }
}

.skeleton {
  background: linear-gradient(90deg, var(--border-color) 25%, rgba(255,255,255,0.08) 50%, var(--border-color) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
</style>
