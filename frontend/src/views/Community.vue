<template>
  <div class="community-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <EmotionParticles
        :emotion="currentUserMood || 'neutral'"
        :density="35"
        class="community__particles-bg"
      />

      <div class="page-content">
        <!-- ============= MOOD CHECK-IN SECTION ============= -->
        <div class="mood-checkin card">
          <div class="mood-checkin__header">
            <h2 class="mood-checkin__title">
              <span class="mood-checkin__title-icon">☀️</span>
              今日心情打卡
            </h2>
            <div v-if="checkinStreak > 0" class="mood-checkin__streak">
              <span class="mood-checkin__streak-fire">🔥</span>
              <span class="mood-checkin__streak-count">连续 {{ checkinStreak }} 天</span>
            </div>
          </div>

          <div class="mood-checkin__emojis">
            <button
              v-for="mood in moodOptions"
              :key="mood.key"
              class="mood-checkin__emoji-btn"
              :class="{ active: selectedMood === mood.key }"
              :style="{ '--mood-color': mood.color, '--mood-bg': mood.bg }"
              @click="selectedMood = mood.key"
            >
              <span class="mood-checkin__emoji">{{ mood.emoji }}</span>
              <span class="mood-checkin__emoji-label">{{ mood.label }}</span>
            </button>
          </div>

          <div class="mood-checkin__note-area">
            <el-input
              v-model="checkinNote"
              type="textarea"
              :rows="2"
              placeholder="记录此刻的心情感受…"
              :maxlength="200"
              show-word-limit
              class="mood-checkin__note-input"
            />
            <el-button
              type="primary"
              :loading="checkinLoading"
              :disabled="!selectedMood"
              @click="handleCheckin"
              class="mood-checkin__btn"
            >
              <el-icon><Check /></el-icon>
              打卡签到
            </el-button>
          </div>

          <!-- Today's checkin stats -->
          <transition name="fade-slide">
            <div v-if="checkinStats" class="mood-checkin__stats">
              <div class="mood-checkin__stats-bar">
                <div
                  v-for="(count, mood) in checkinStats.today_moods"
                  :key="mood"
                  class="mood-checkin__stats-segment"
                  :style="{ flex: count, background: getMoodColor(mood) }"
                  :title="`${getMoodLabel(mood)}: ${count}人`"
                />
              </div>
              <div class="mood-checkin__stats-label">
                今日 {{ checkinStats.total_checkins }} 人已打卡
              </div>
            </div>
          </transition>
        </div>

        <!-- ============= HOT TOPICS ============= -->
        <div class="hot-topics card">
          <div class="hot-topics__header">
            <h3 class="hot-topics__title">
              <span class="hot-topics__icon">🔥</span>
              热门话题
            </h3>
          </div>
          <div class="hot-topics__tags">
            <el-tag
              v-for="topic in hotTopics"
              :key="topic.id || topic.name"
              :type="topic.hot ? 'danger' : 'primary'"
              effect="plain"
              :hit="topic.hot"
              class="hot-topics__tag"
              @click="searchTopic(topic.name)"
            >
              <span v-if="topic.hot" class="hot-topics__tag-fire">🔥</span>
              #{{ topic.name }}
              <span class="hot-topics__tag-count">{{ topic.count }}</span>
            </el-tag>
            <div v-if="hotTopics.length === 0 && !hotTopicsLoading" class="hot-topics__empty">
              <span>暂无热门话题</span>
            </div>
          </div>
        </div>

        <!-- ============= FEED (动态流) ============= -->
        <div class="feed">
          <div class="feed__header">
            <h3 class="feed__title">
              <span class="feed__title-icon">📱</span>
              动态广场
            </h3>
            <div class="feed__sort">
              <el-radio-group v-model="feedSort" size="small" @change="refreshFeed">
                <el-radio-button value="latest">最新</el-radio-button>
                <el-radio-button value="hot">最热</el-radio-button>
              </el-radio-group>
            </div>
          </div>

          <!-- Loading -->
          <div v-if="feedLoading && posts.length === 0" class="feed__loading">
            <el-skeleton :rows="5" animated />
          </div>

          <!-- Empty state -->
          <div v-else-if="posts.length === 0" class="feed__empty">
            <div class="feed__empty-icon">📝</div>
            <div class="feed__empty-title">还没有动态</div>
            <div class="feed__empty-desc">成为第一个分享心情的人吧！</div>
            <el-button type="primary" @click="createDialogVisible = true">
              发布第一条动态
            </el-button>
          </div>

          <!-- Post list -->
          <transition-group v-else name="post-anim" tag="div" class="feed__list">
            <div v-for="post in posts" :key="post.id" class="post-card card">
              <!-- Post header -->
              <div class="post-card__header">
                <div class="post-card__user">
                  <el-avatar
                    :size="42"
                    :src="post.user?.avatar"
                    class="post-card__avatar"
                  >
                    {{ post.user?.username?.[0] || '?' }}
                  </el-avatar>
                  <div class="post-card__user-info">
                    <span class="post-card__username">{{ post.user?.username || '匿名用户' }}</span>
                    <span class="post-card__time">{{ formatTime(post.created_at) }}</span>
                  </div>
                </div>
                <el-tag
                  v-if="post.mood"
                  :color="getMoodColor(post.mood)"
                  class="post-card__mood-tag"
                  size="small"
                  effect="dark"
                >
                  {{ getMoodEmoji(post.mood) }} {{ getMoodLabel(post.mood) }}
                </el-tag>
              </div>

              <!-- Post content -->
              <div class="post-card__body">
                <p class="post-card__text">{{ post.content }}</p>
                <div v-if="post.image_url" class="post-card__image-wrap">
                  <img
                    :src="post.image_url"
                    alt="post image"
                    class="post-card__image"
                    @click="previewImage(post.image_url)"
                    loading="lazy"
                  />
                </div>
              </div>

              <!-- Post actions -->
              <div class="post-card__actions">
                <button
                  class="post-card__action-btn"
                  :class="{ liked: post.is_liked }"
                  @click="toggleLike(post)"
                >
                  <el-icon :size="18">
                    <StarFilled v-if="post.is_liked" />
                    <Star v-else />
                  </el-icon>
                  <span>{{ post.likes_count || 0 }}</span>
                </button>
                <button
                  class="post-card__action-btn"
                  @click="toggleComments(post)"
                >
                  <el-icon :size="18"><ChatLineRound /></el-icon>
                  <span>{{ post.comments_count || 0 }}</span>
                </button>
              </div>

              <!-- Comments section (expandable) -->
              <transition name="expand">
                <div v-if="expandedPostId === post.id" class="post-card__comments">
                  <div class="post-card__comments-divider"></div>
                  <div class="post-card__comments-list">
                    <div v-if="commentsLoading[post.id]" class="post-card__comments-loading">
                      <el-skeleton :rows="2" animated />
                    </div>
                    <div
                      v-for="comment in postComments[post.id]"
                      :key="comment.id"
                      class="post-card__comment"
                    >
                      <el-avatar
                        :size="28"
                        :src="comment.user?.avatar"
                        class="post-card__comment-avatar"
                      >
                        {{ comment.user?.username?.[0] || '?' }}
                      </el-avatar>
                      <div class="post-card__comment-body">
                        <div class="post-card__comment-header">
                          <span class="post-card__comment-username">{{ comment.user?.username || '匿名' }}</span>
                          <span class="post-card__comment-time">{{ formatTime(comment.created_at) }}</span>
                        </div>
                        <p class="post-card__comment-text">{{ comment.content }}</p>
                      </div>
                    </div>
                    <div v-if="!commentsLoading[post.id] && (!postComments[post.id] || postComments[post.id].length === 0)" class="post-card__comments-empty">
                      暂无评论，来说点什么吧~
                    </div>
                  </div>
                  <div class="post-card__comment-input">
                    <el-input
                      v-model="commentTexts[post.id]"
                      placeholder="写下你的评论…"
                      size="small"
                      :maxlength="200"
                      @keyup.enter="submitComment(post)"
                    >
                      <template #append>
                        <el-button
                          type="primary"
                          size="small"
                          :loading="commentSubmitting[post.id]"
                          :disabled="!commentTexts[post.id]?.trim()"
                          @click="submitComment(post)"
                        >
                          发送
                        </el-button>
                      </template>
                    </el-input>
                  </div>
                </div>
              </transition>
            </div>
          </transition-group>

          <!-- Load more -->
          <div v-if="hasMore && posts.length > 0" class="feed__load-more">
            <el-button
              :loading="feedLoading"
              type="primary"
              plain
              @click="loadMore"
            >
              {{ feedLoading ? '加载中…' : '加载更多' }}
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- ============= FLOATING ACTION BUTTON ============= -->
    <teleport to="body">
      <div class="community-fab">
        <el-button
          type="primary"
          circle
          :icon="Plus"
          size="large"
          class="community-fab__btn"
          @click="createDialogVisible = true"
        />
      </div>

      <!-- Create Post Dialog -->
      <el-dialog
        v-model="createDialogVisible"
        title="发布动态"
        width="520px"
        class="create-dialog"
        :close-on-click-modal="false"
        destroy-on-close
      >
        <div class="create-dialog__body">
          <div class="create-dialog__mood-select">
            <label class="create-dialog__label">心情标签</label>
            <div class="create-dialog__emojis">
              <button
                v-for="mood in moodOptions"
                :key="mood.key"
                class="create-dialog__emoji-btn"
                :class="{ active: createMood === mood.key }"
                :style="{ '--mood-color': mood.color }"
                @click="createMood = mood.key"
              >
                <span class="create-dialog__emoji">{{ mood.emoji }}</span>
                <span class="create-dialog__emoji-label">{{ mood.label }}</span>
              </button>
            </div>
          </div>

          <div class="create-dialog__content">
            <label class="create-dialog__label">分享内容</label>
            <el-input
              v-model="createContent"
              type="textarea"
              :rows="4"
              placeholder="今天想和大家分享什么？"
              :maxlength="1000"
              show-word-limit
            />
          </div>

          <div class="create-dialog__image">
            <label class="create-dialog__label">图片链接（选填）</label>
            <el-input
              v-model="createImageUrl"
              placeholder="输入图片URL"
              clearable
            >
              <template #prefix>
                <el-icon><Picture /></el-icon>
              </template>
            </el-input>
            <div v-if="createImageUrl" class="create-dialog__preview">
              <img :src="createImageUrl" alt="preview" @error="imagePreviewError = true" />
              <el-button
                v-if="imagePreviewError"
                type="danger"
                size="small"
                @click="createImageUrl = ''; imagePreviewError = false"
              >
                移除无效图片
              </el-button>
            </div>
          </div>
        </div>

        <template #footer>
          <el-button @click="createDialogVisible = false">取消</el-button>
          <el-button
            type="primary"
            :loading="createLoading"
            :disabled="!createContent.trim()"
            @click="handleCreatePost"
          >
            发布
          </el-button>
        </template>
      </el-dialog>
    </teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Check, ChatLineRound, Star, StarFilled,
  Picture, MagicStick, TrendCharts
} from '@element-plus/icons-vue'
import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
import EmotionParticles from '@/components/EmotionParticles.vue'
import { communityAPI } from '@/api'

// ==================== Mood Constants ====================
const moodOptions = [
  { key: 'happy', emoji: '😄', label: '开心', color: '#f59e0b', bg: 'rgba(245,158,11,0.12)' },
  { key: 'excited', emoji: '🤩', label: '兴奋', color: '#8b5cf6', bg: 'rgba(139,92,246,0.12)' },
  { key: 'peaceful', emoji: '😌', label: '平静', color: '#10b981', bg: 'rgba(16,185,129,0.12)' },
  { key: 'loved', emoji: '🥰', label: '幸福', color: '#ec4899', bg: 'rgba(236,72,153,0.12)' },
  { key: 'sad', emoji: '😢', label: '伤心', color: '#3b82f6', bg: 'rgba(59,130,246,0.12)' },
  { key: 'anxious', emoji: '😰', label: '焦虑', color: '#f97316', bg: 'rgba(249,115,22,0.12)' },
  { key: 'angry', emoji: '😡', label: '愤怒', color: '#ef4444', bg: 'rgba(239,68,68,0.12)' },
  { key: 'tired', emoji: '😴', label: '疲惫', color: '#6b7280', bg: 'rgba(107,114,128,0.12)' },
  { key: 'surprised', emoji: '😲', label: '惊讶', color: '#14b8a6', bg: 'rgba(20,184,166,0.12)' },
  { key: 'neutral', emoji: '😐', label: '一般', color: '#9ca3af', bg: 'rgba(156,163,175,0.12)' },
]

const moodMap = moodOptions.reduce((map, m) => {
  map[m.key] = m
  return map
}, {})

function getMoodEmoji(key) { return moodMap[key]?.emoji || '😐' }
function getMoodLabel(key) { return moodMap[key]?.label || '一般' }
function getMoodColor(key) { return moodMap[key]?.color || '#9ca3af' }

// ==================== State ====================
const router = useRouter()

// Check-in
const selectedMood = ref(null)
const checkinNote = ref('')
const checkinLoading = ref(false)
const checkinStreak = ref(0)
const checkinStats = ref(null)
const currentUserMood = ref(null)

// Hot topics
const hotTopics = ref([])
const hotTopicsLoading = ref(false)

// Feed
const posts = ref([])
const feedLoading = ref(false)
const feedSort = ref('latest')
const currentPage = ref(1)
const hasMore = ref(true)
const pageSize = 10

// Comments
const expandedPostId = ref(null)
const postComments = reactive({})
const commentsLoading = reactive({})
const commentTexts = reactive({})
const commentSubmitting = reactive({})

// Create post
const createDialogVisible = ref(false)
const createContent = ref('')
const createMood = ref(null)
const createImageUrl = ref('')
const createLoading = ref(false)
const imagePreviewError = ref(false)

// ==================== Lifecycle ====================
onMounted(() => {
  loadCheckinStats()
  loadHotTopics()
  refreshFeed()
  loadMyCheckin()
})

// ==================== Mood Check-in ====================
async function loadCheckinStats() {
  try {
    const res = await communityAPI.getCheckinStats()
    checkinStats.value = res.data
  } catch {
    // Silent fail
  }
}

async function loadMyCheckin() {
  try {
    const res = await communityAPI.getPosts({ my_checkin: true, page: 1, page_size: 1 })
    if (res.data?.items?.length > 0) {
      const last = res.data.items[0]
      if (last.mood) {
        currentUserMood.value = last.mood
      }
      if (last.checkin_streak !== undefined) {
        checkinStreak.value = last.checkin_streak
      }
    }
  } catch {
    // Silent fail
  }
}

async function handleCheckin() {
  if (!selectedMood.value) return

  checkinLoading.value = true
  try {
    const res = await communityAPI.checkin({
      mood: selectedMood.value,
      note: checkinNote.value
    })
    ElMessage.success('打卡成功！🎉')
    currentUserMood.value = selectedMood.value
    checkinStreak.value = res.data.streak || checkinStreak.value + 1
    checkinNote.value = ''
    selectedMood.value = null
    await loadCheckinStats()
    await refreshFeed()
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '打卡失败，请稍后重试')
  } finally {
    checkinLoading.value = false
  }
}

// ==================== Hot Topics ====================
async function loadHotTopics() {
  hotTopicsLoading.value = true
  try {
    const res = await communityAPI.getHotTopics()
    hotTopics.value = res.data?.topics || res.data || []
  } catch {
    hotTopics.value = []
  } finally {
    hotTopicsLoading.value = false
  }
}

function searchTopic(name) {
  ElMessage.info(`搜索话题: #${name}`)
}

// ==================== Feed / Posts ====================
async function refreshFeed() {
  currentPage.value = 1
  hasMore.value = true
  posts.value = []
  await loadMore()
}

async function loadMore() {
  if (feedLoading.value || !hasMore.value) return

  feedLoading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      sort: feedSort.value
    }
    const res = await communityAPI.getPosts(params)
    const data = res.data
    const items = data.items || data.posts || data || []

    if (currentPage.value === 1) {
      posts.value = items
    } else {
      posts.value = [...posts.value, ...items]
    }

    hasMore.value = items.length >= pageSize
    currentPage.value++
  } catch (err) {
    ElMessage.error('加载动态失败')
  } finally {
    feedLoading.value = false
  }
}

// ==================== Like / Unlike ====================
async function toggleLike(post) {
  try {
    await communityAPI.likePost(post.id)
    post.is_liked = !post.is_liked
    post.likes_count = (post.likes_count || 0) + (post.is_liked ? 1 : -1)
  } catch {
    ElMessage.error('操作失败')
  }
}

// ==================== Comments ====================
async function toggleComments(post) {
  if (expandedPostId.value === post.id) {
    expandedPostId.value = null
    return
  }

  expandedPostId.value = post.id

  if (!postComments[post.id]) {
    commentsLoading[post.id] = true
    try {
      const res = await communityAPI.getComments(post.id)
      postComments[post.id] = res.data?.comments || res.data || []
    } catch {
      postComments[post.id] = []
    } finally {
      commentsLoading[post.id] = false
    }
  }
}

async function submitComment(post) {
  const text = commentTexts[post.id]?.trim()
  if (!text) return

  commentSubmitting[post.id] = true
  try {
    const res = await communityAPI.createComment(post.id, { content: text })
    if (!postComments[post.id]) {
      postComments[post.id] = []
    }
    postComments[post.id].push(res.data?.comment || res.data || { content: text })
    post.comments_count = (post.comments_count || 0) + 1
    commentTexts[post.id] = ''
    ElMessage.success('评论成功')
  } catch {
    ElMessage.error('评论失败')
  } finally {
    commentSubmitting[post.id] = false
  }
}

// ==================== Create Post ====================
async function handleCreatePost() {
  if (!createContent.value.trim()) return

  createLoading.value = true
  try {
    const data = {
      content: createContent.value
    }
    if (createMood.value) data.mood = createMood.value
    if (createImageUrl.value) data.image_url = createImageUrl.value

    const res = await communityAPI.createPost(data)
    const newPost = res.data?.post || res.data

    posts.value.unshift(newPost)
    createDialogVisible.value = false
    createContent.value = ''
    createMood.value = null
    createImageUrl.value = ''
    imagePreviewError.value = false
    ElMessage.success('发布成功！🎉')
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '发布失败')
  } finally {
    createLoading.value = false
  }
}

// ==================== Helpers ====================
function formatTime(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (seconds < 60) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`

  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

function previewImage(url) {
  ElMessageBox.alert(
    `<div style="text-align:center"><img src="${url}" style="max-width:100%;max-height:70vh;border-radius:8px" /></div>`,
    '图片预览',
    { dangerouslyUseHTMLString: true, showConfirmButton: false, closeOnClickModal: true }
  )
}
</script>

<style lang="scss" scoped>
// ==================== Layout ====================
.community-layout {
  min-height: 100vh;
  background: var(--bg-primary);

  .page-container {
    margin-left: var(--sidebar-width);
    transition: margin-left var(--transition-normal);
    position: relative;
    min-height: 100vh;
  }

  .page-content {
    padding: 100px 24px 120px;
    max-width: 820px;
    margin: 0 auto;
    position: relative;
    z-index: 1;
  }

  @media (max-width: 768px) {
    .page-container {
      margin-left: 0;
    }
    .page-content {
      padding: 80px 12px 100px;
    }
  }
}

.community__particles-bg {
  position: fixed;
  top: 0;
  left: var(--sidebar-width);
  width: calc(100% - var(--sidebar-width));
  height: 100vh;
  pointer-events: none;
  z-index: 0;

  @media (max-width: 768px) {
    left: 0;
    width: 100%;
  }
}

// ==================== Card Base ====================
.card {
  background: var(--bg-card);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 20px;
  transition: all var(--transition-fast);
}

// ==================== Mood Check-in ====================
.mood-checkin {
  margin-bottom: 20px;

  &__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 18px;
    flex-wrap: wrap;
    gap: 8px;
  }

  &__title {
    font-size: 1.15rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--text-primary);
    margin: 0;
  }

  &__title-icon {
    font-size: 1.3rem;
  }

  &__streak {
    display: flex;
    align-items: center;
    gap: 6px;
    background: linear-gradient(135deg, rgba(245,158,11,0.12), rgba(239,68,68,0.12));
    padding: 6px 14px;
    border-radius: 20px;
    border: 1px solid rgba(245,158,11,0.2);
  }

  &__streak-fire {
    font-size: 1.1rem;
  }

  &__streak-count {
    font-size: 0.85rem;
    font-weight: 600;
    color: #f59e0b;
  }

  &__emojis {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 16px;
    justify-content: center;
  }

  &__emoji-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    padding: 10px 12px;
    border-radius: 14px;
    border: 2px solid transparent;
    background: var(--bg-secondary);
    cursor: pointer;
    transition: all var(--transition-fast);
    min-width: 64px;

    &:hover {
      transform: translateY(-3px);
      box-shadow: 0 6px 20px rgba(0,0,0,0.1);
      border-color: var(--mood-color);
      background: var(--mood-bg);
    }

    &.active {
      border-color: var(--mood-color);
      background: var(--mood-bg);
      transform: translateY(-3px);
      box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }
  }

  &__emoji {
    font-size: 1.8rem;
    line-height: 1;
    transition: transform var(--transition-fast);

    .mood-checkin__emoji-btn:hover &,
    .mood-checkin__emoji-btn.active & {
      transform: scale(1.15);
    }
  }

  &__emoji-label {
    font-size: 0.72rem;
    color: var(--text-muted);
    font-weight: 500;
    white-space: nowrap;
  }

  &__note-area {
    display: flex;
    gap: 12px;
    align-items: flex-start;

    @media (max-width: 480px) {
      flex-direction: column;
    }
  }

  &__note-input {
    flex: 1;

    :deep(.el-textarea__inner) {
      background: var(--bg-secondary);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-sm);
      color: var(--text-primary);
      font-size: 0.9rem;
      resize: none;

      &:focus {
        border-color: var(--emotion-primary);
      }
    }
  }

  &__btn {
    flex-shrink: 0;
    height: 52px;
    padding: 0 28px;
    border-radius: var(--border-radius-sm);
    font-weight: 600;
    background: var(--emotion-gradient);
    border: none;

    &:hover {
      opacity: 0.9;
      transform: translateY(-1px);
    }
  }

  &__stats {
    margin-top: 16px;
    padding-top: 14px;
    border-top: 1px solid var(--border-color);
  }

  &__stats-bar {
    display: flex;
    height: 6px;
    border-radius: 3px;
    overflow: hidden;
    gap: 2px;
    margin-bottom: 8px;
  }

  &__stats-segment {
    border-radius: 3px;
    transition: flex 0.5s ease;
    min-width: 4px;
  }

  &__stats-label {
    font-size: 0.78rem;
    color: var(--text-muted);
    text-align: center;
  }
}

// ==================== Hot Topics ====================
.hot-topics {
  margin-bottom: 20px;

  &__header {
    margin-bottom: 14px;
  }

  &__title {
    font-size: 1rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--text-primary);
    margin: 0;
  }

  &__icon {
    font-size: 1.1rem;
  }

  &__tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  &__tag {
    cursor: pointer;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.82rem;
    transition: all var(--transition-fast);

    &:hover {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }
  }

  &__tag-fire {
    margin-right: 2px;
  }

  &__tag-count {
    margin-left: 4px;
    opacity: 0.7;
    font-size: 0.75rem;
  }

  &__empty {
    font-size: 0.85rem;
    color: var(--text-muted);
    padding: 8px 0;
  }
}

// ==================== Feed ====================
.feed {
  &__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
    flex-wrap: wrap;
    gap: 8px;
  }

  &__title {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0;
  }

  &__title-icon {
    font-size: 1.2rem;
  }

  &__loading {
    padding: 40px 20px;
  }

  &__empty {
    text-align: center;
    padding: 60px 20px;
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius-md);
  }

  &__empty-icon {
    font-size: 3rem;
    margin-bottom: 16px;
  }

  &__empty-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 8px;
  }

  &__empty-desc {
    font-size: 0.9rem;
    color: var(--text-muted);
    margin-bottom: 20px;
  }

  &__list {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  &__load-more {
    text-align: center;
    padding: 24px 0;
  }
}

// ==================== Post Card ====================
.post-card {
  transition: all var(--transition-fast);

  &:hover {
    box-shadow: 0 8px 32px rgba(0,0,0,0.08);
    transform: translateY(-1px);
  }

  &__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }

  &__user {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  &__avatar {
    flex-shrink: 0;
    border: 2px solid var(--border-color);
  }

  &__user-info {
    display: flex;
    flex-direction: column;
  }

  &__username {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__time {
    font-size: 0.75rem;
    color: var(--text-muted);
  }

  &__mood-tag {
    border: none;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 12px;
    flex-shrink: 0;
  }

  &__body {
    margin-bottom: 14px;
  }

  &__text {
    font-size: 0.95rem;
    line-height: 1.6;
    color: var(--text-primary);
    margin: 0 0 12px;
    white-space: pre-wrap;
    word-break: break-word;
  }

  &__image-wrap {
    border-radius: var(--border-radius-sm);
    overflow: hidden;
    cursor: pointer;
    position: relative;

    &::after {
      content: '🔍';
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%) scale(0);
      font-size: 2rem;
      opacity: 0;
      transition: all var(--transition-fast);
    }

    &:hover::after {
      transform: translate(-50%, -50%) scale(1);
      opacity: 0.8;
    }

    &:hover img {
      transform: scale(1.02);
    }
  }

  &__image {
    width: 100%;
    max-height: 360px;
    object-fit: cover;
    border-radius: var(--border-radius-sm);
    transition: transform var(--transition-normal);
    display: block;
  }

  &__actions {
    display: flex;
    gap: 24px;
    padding-top: 10px;
    border-top: 1px solid var(--border-color);
  }

  &__action-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    cursor: pointer;
    border-radius: 8px;
    font-size: 0.85rem;
    transition: all var(--transition-fast);

    &:hover {
      background: var(--bg-secondary);
      color: var(--text-secondary);
    }

    &.liked {
      color: var(--emotion-primary);

      &:hover {
        background: var(--emotion-light);
      }
    }
  }

  // ===== Comments section =====
  &__comments {
    margin-top: 12px;
    overflow: hidden;
  }

  &__comments-divider {
    height: 1px;
    background: var(--border-color);
    margin-bottom: 12px;
  }

  &__comments-loading {
    padding: 12px 0;
  }

  &__comments-list {
    max-height: 320px;
    overflow-y: auto;
    margin-bottom: 12px;
    scrollbar-width: thin;
    scrollbar-color: var(--border-color) transparent;

    &::-webkit-scrollbar {
      width: 4px;
    }

    &::-webkit-scrollbar-thumb {
      background: var(--border-color);
      border-radius: 2px;
    }
  }

  &__comment {
    display: flex;
    gap: 10px;
    padding: 10px 0;
    border-bottom: 1px solid var(--border-color);

    &:last-child {
      border-bottom: none;
    }
  }

  &__comment-avatar {
    flex-shrink: 0;
    margin-top: 2px;
  }

  &__comment-body {
    flex: 1;
    min-width: 0;
  }

  &__comment-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;
  }

  &__comment-username {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--text-secondary);
  }

  &__comment-time {
    font-size: 0.7rem;
    color: var(--text-muted);
  }

  &__comment-text {
    font-size: 0.85rem;
    color: var(--text-primary);
    line-height: 1.5;
    margin: 0;
    word-break: break-word;
  }

  &__comments-empty {
    text-align: center;
    padding: 16px 0;
    font-size: 0.85rem;
    color: var(--text-muted);
  }

  &__comment-input {
    :deep(.el-input-group__append) {
      background: transparent;
      border: none;
      padding: 0;
    }
  }
}

// ==================== FAB ====================
.community-fab {
  position: fixed;
  bottom: 32px;
  right: 32px;
  z-index: 999;

  &__btn {
    width: 56px;
    height: 56px;
    font-size: 1.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.25);
    background: var(--emotion-gradient);
    border: none;
    transition: all var(--transition-fast);

    &:hover {
      transform: scale(1.08);
      box-shadow: 0 12px 40px rgba(0,0,0,0.3);
    }
  }

  @media (max-width: 768px) {
    bottom: 20px;
    right: 20px;

    &__btn {
      width: 48px;
      height: 48px;
    }
  }
}

// ==================== Create Dialog ====================
.create-dialog {
  :deep(.el-dialog__header) {
    padding: 20px 24px 0;
    border-bottom: 1px solid var(--border-color);
    margin: 0;

    .el-dialog__title {
      font-size: 1.1rem;
      font-weight: 700;
      color: var(--text-primary);
    }
  }

  :deep(.el-dialog__body) {
    padding: 24px;
  }

  :deep(.el-dialog__footer) {
    padding: 0 24px 20px;
    border-top: 1px solid var(--border-color);
    padding-top: 16px;
  }

  &__body {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  &__label {
    display: block;
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 8px;
  }

  &__emojis {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  &__emoji-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    padding: 8px 10px;
    border-radius: 12px;
    border: 2px solid transparent;
    background: var(--bg-secondary);
    cursor: pointer;
    transition: all var(--transition-fast);
    min-width: 54px;

    &:hover {
      border-color: var(--mood-color);
      background: rgba(from var(--mood-color) r g b / 0.08);
    }

    &.active {
      border-color: var(--mood-color);
      background: rgba(from var(--mood-color) r g b / 0.12);
      transform: translateY(-2px);
    }
  }

  &__emoji {
    font-size: 1.4rem;
    line-height: 1;
  }

  &__emoji-label {
    font-size: 0.65rem;
    color: var(--text-muted);
    font-weight: 500;
  }

  &__content {
    :deep(.el-textarea__inner) {
      background: var(--bg-secondary);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-sm);
      color: var(--text-primary);
      resize: none;

      &:focus {
        border-color: var(--emotion-primary);
      }
    }
  }

  &__image {
    :deep(.el-input__wrapper) {
      background: var(--bg-secondary);
      border-radius: var(--border-radius-sm);
      box-shadow: none;
      border: 1px solid var(--border-color);

      &:focus-within {
        border-color: var(--emotion-primary);
      }
    }
  }

  &__preview {
    margin-top: 10px;
    border-radius: var(--border-radius-sm);
    overflow: hidden;
    position: relative;

    img {
      width: 100%;
      max-height: 200px;
      object-fit: cover;
      border-radius: var(--border-radius-sm);
    }
  }
}

// ==================== Transitions ====================
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.post-anim-enter-active {
  transition: all 0.4s ease;
}

.post-anim-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.expand-enter-active,
.expand-leave-active {
  transition: all 0.25s ease-in-out;
  overflow: hidden;
}

.expand-enter-from,
.expand-leave-to {
  max-height: 0;
  opacity: 0;
}

.expand-enter-to,
.expand-leave-from {
  max-height: 600px;
  opacity: 1;
}

// ==================== Responsive ====================
@media (max-width: 640px) {
  .mood-checkin {
    &__emojis {
      gap: 6px;
    }
    &__emoji-btn {
      min-width: 52px;
      padding: 8px 8px;
    }
    &__emoji {
      font-size: 1.4rem;
    }
  }

  .post-card {
    &__header {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
    }
  }

  .feed__sort {
    width: 100%;
    :deep(.el-radio-group) {
      width: 100%;
      .el-radio-button {
        flex: 1;
        .el-radio-button__inner {
          width: 100%;
        }
      }
    }
  }
}
</style>
