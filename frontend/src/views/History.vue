<template>
  <div class="history-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <div class="page-content">
        <div class="page-header">
          <h1>历史记录</h1>
          <p>查看和管理您的情绪识别历史数据</p>
        </div>

        <!-- Statistics summary cards -->
        <div class="grid-4" style="margin-bottom: 24px;">
          <div class="stat-card">
            <div class="stat-icon"><el-icon :size="24"><DataBoard /></el-icon></div>
            <div class="stat-value">{{ statistics.total_records || 0 }}</div>
            <div class="stat-label">总记录数</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon"><el-icon :size="24"><TrendCharts /></el-icon></div>
            <div class="stat-value">{{ dominantEmoji }} {{ dominantLabel }}</div>
            <div class="stat-label">主要情绪</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon"><el-icon :size="24"><DataAnalysis /></el-icon></div>
            <div class="stat-value">{{ averageConfidence }}%</div>
            <div class="stat-label">平均置信度</div>
          </div>
          <div class="stat-card">
            <div class="stat-icon"><el-icon :size="24"><Calendar /></el-icon></div>
            <div class="stat-value">{{ todayCount }}</div>
            <div class="stat-label">今日记录</div>
          </div>
        </div>

        <!-- Trend chart -->
        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <h3>情绪趋势</h3>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              size="small"
              @change="fetchData"
            />
          </div>
          <div style="height: 250px;">
            <MoodTrend
              :history="displayHistory"
              :emotion="emotionStore.currentEmotion"
            />
          </div>
        </div>

        <!-- Filters & Table -->
        <div class="card" style="padding: 0;">
          <div class="history__toolbar">
            <div class="history__filters">
              <el-select
                v-model="emotionFilter"
                placeholder="情绪类型"
                clearable
                size="default"
                style="width: 140px;"
                @change="fetchData"
              >
                <el-option
                  v-for="(label, key) in emotionLabels"
                  :key="key"
                  :label="`${emotionEmojis[key]} ${label}`"
                  :value="key"
                />
              </el-select>

              <el-select
                v-model="modalityFilter"
                placeholder="模态类型"
                clearable
                size="default"
                style="width: 130px;"
                @change="fetchData"
              >
                <el-option label="面部" value="face" />
                <el-option label="语音" value="voice" />
                <el-option label="文本" value="text" />
              </el-select>

              <el-select
                v-model="pageSize"
                placeholder="每页条数"
                size="default"
                style="width: 120px;"
                @change="fetchData"
              >
                <el-option label="10条/页" :value="10" />
                <el-option label="20条/页" :value="20" />
                <el-option label="50条/页" :value="50" />
              </el-select>
            </div>

            <div class="history__actions">
              <el-button @click="exportCSV" :icon="'Download'" plain>
                导出CSV
              </el-button>
              <el-button @click="exportJSON" :icon="'Download'" plain>
                导出JSON
              </el-button>
              <el-button @click="refreshData" :icon="'Refresh'" circle />
            </div>
          </div>

          <!-- Table -->
          <el-table
            :data="records"
            style="width: 100%"
            stripe
            v-loading="loading"
            empty-text="暂无情绪记录"
            @row-click="handleRowClick"
          >
            <el-table-column label="时间" width="180">
              <template #default="{ row }">
                <span class="history__time">
                  {{ formatTime(row.timestamp) }}
                </span>
              </template>
            </el-table-column>

            <el-table-column label="情绪" width="120">
              <template #default="{ row }">
                <span class="emotion-badge">
                  <span class="emotion-emoji">{{ emotionEmojis[row.emotion] || '😐' }}</span>
                  {{ emotionLabels[row.emotion] || '平静' }}
                </span>
              </template>
            </el-table-column>

            <el-table-column label="置信度" width="120">
              <template #default="{ row }">
                <div class="history__confidence">
                  <div class="history__conf-bar">
                    <div
                      class="history__conf-fill"
                      :style="{ width: `${Math.round((row.confidence || 0) * 100)}%` }"
                    ></div>
                  </div>
                  <span>{{ Math.round((row.confidence || 0) * 100) }}%</span>
                </div>
              </template>
            </el-table-column>

            <el-table-column label="模态" width="160">
              <template #default="{ row }">
                <div class="history__modalities">
                  <el-tag
                    v-for="mod in (row.modalities ? Object.keys(row.modalities) : [])"
                    :key="mod"
                    size="small"
                    :type="mod === 'face' ? 'primary' : mod === 'voice' ? 'danger' : 'success'"
                    effect="plain"
                  >
                    {{ mod === 'face' ? '📷 面部' : mod === 'voice' ? '🎤 语音' : '📝 文本' }}
                  </el-tag>
                  <span v-if="!row.modalities" class="history__modality-none">-</span>
                </div>
              </template>
            </el-table-column>

            <el-table-column label="情绪分数" min-width="200">
              <template #default="{ row }">
                <div class="history__scores">
                  <div
                    v-for="(val, emo) in (row.scores || {})"
                    :key="emo"
                    class="history__score-dot"
                    :style="{ background: emotionColors[emo] || '#667eea', opacity: Math.max(0.2, val) }"
                    :title="`${emotionLabels[emo] || emo}: ${Math.round(val * 100)}%`"
                  />
                </div>
              </template>
            </el-table-column>

            <el-table-column label="操作" width="80" fixed="right">
              <template #default="{ row }">
                <el-button text type="danger" :icon="'Delete'" size="small" @click.stop="deleteRecord(row.id)" />
              </template>
            </el-table-column>
          </el-table>

          <!-- Pagination -->
          <div class="history__pagination">
            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="totalRecords"
              layout="prev, pager, next, total"
              @current-change="fetchData"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useEmotionStore } from '@/stores/emotion'
import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
import MoodTrend from '@/components/MoodTrend.vue'
import { saveAs } from 'file-saver'
import dayjs from 'dayjs'

const emotionStore = useEmotionStore()

// State
const records = ref([])
const loading = ref(false)
const totalRecords = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const dateRange = ref(null)
const emotionFilter = ref(null)
const modalityFilter = ref(null)

// Emotion mapping
const emotionEmojis = {
  happy: '😊', sad: '😢', angry: '😠', fear: '😨',
  surprise: '😲', disgust: '🤢', neutral: '😐', anxious: '😰', calm: '😌'
}
const emotionLabels = {
  happy: '开心', sad: '悲伤', angry: '愤怒', fear: '恐惧',
  surprise: '惊喜', disgust: '厌恶', neutral: '平静', anxious: '焦虑', calm: '放松'
}
const emotionColors = {
  happy: '#f6d365', sad: '#a8c0ff', angry: '#ff6b6b', fear: '#a18cd1',
  surprise: '#f093fb', disgust: '#4facfe', neutral: '#667eea', anxious: '#f5af19', calm: '#11998e'
}

// Computed
const statistics = computed(() => emotionStore.statistics)
const dominantEmoji = computed(() => {
  const emo = statistics.value.dominant_emotion || 'neutral'
  return emotionEmojis[emo] || '😐'
})
const dominantLabel = computed(() => {
  const emo = statistics.value.dominant_emotion || 'neutral'
  return emotionLabels[emo] || '平静'
})
const averageConfidence = computed(() => {
  return Math.round((statistics.value.average_confidence || 0) * 100)
})
const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  const daily = statistics.value.daily_counts || []
  const found = daily.find(d => d.date === today)
  return found?.count || 0
})

const displayHistory = computed(() => {
  if (records.value.length > 0) return records.value
  return emotionStore.history.slice(-50)
})

// Methods
function formatTime(ts) {
  if (!ts) return '-'
  return dayjs(ts).format('MM-DD HH:mm:ss')
}

async function fetchData() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
    }
    if (emotionFilter.value) params.emotion = emotionFilter.value
    if (modalityFilter.value) params.modality = modalityFilter.value
    if (dateRange.value) {
      params.start_date = dayjs(dateRange.value[0]).format('YYYY-MM-DD')
      params.end_date = dayjs(dateRange.value[1]).format('YYYY-MM-DD')
    }

    const res = await emotionStore.fetchHistory(params)
    records.value = res.records || res || []
    totalRecords.value = res.total || records.value.length
  } catch (e) {
    console.error('Failed to fetch history:', e)
  } finally {
    loading.value = false
  }
}

function refreshData() {
  fetchData()
  emotionStore.fetchStatistics()
}

async function exportCSV() {
  try {
    const res = await emotionStore.exportData({ format: 'csv' })
    const blob = new Blob([res.data], { type: 'text/csv;charset=utf-8' })
    saveAs(blob, `emotion_history_${dayjs().format('YYYYMMDD_HHmmss')}.csv`)
  } catch (e) {
    console.error('Export failed:', e)
  }
}

async function exportJSON() {
  try {
    const res = await emotionStore.exportData({ format: 'json' })
    const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' })
    saveAs(blob, `emotion_history_${dayjs().format('YYYYMMDD_HHmmss')}.json`)
  } catch (e) {
    console.error('Export failed:', e)
  }
}

async function deleteRecord(id) {
  try {
    const { emotionAPI } = await import('@/api')
    await emotionAPI.deleteRecord(id)
    fetchData()
  } catch (e) {
    console.error('Delete failed:', e)
  }
}

function handleRowClick(row) {
  // Could show detail modal
}

onMounted(() => {
  fetchData()
  emotionStore.fetchStatistics()
})
</script>

<style lang="scss" scoped>
.history {
  &__toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border-color);
  }

  &__filters {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  &__time {
    font-size: 0.85rem;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }

  &__confidence {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  &__conf-bar {
    width: 60px;
    height: 6px;
    border-radius: 3px;
    background: var(--border-color);
    overflow: hidden;
  }

  &__conf-fill {
    height: 100%;
    border-radius: 3px;
    background: var(--emotion-gradient);
    transition: width 0.6s ease;
  }

  &__modalities {
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
  }

  &__modality-none {
    color: var(--text-muted);
    font-size: 0.8rem;
  }

  &__scores {
    display: flex;
    gap: 4px;
    align-items: center;
  }

  &__score-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    transition: opacity var(--transition-fast);
  }

  &__pagination {
    display: flex;
    justify-content: center;
    padding: 16px 20px;
    border-top: 1px solid var(--border-color);
  }

  // Modality tag colors
  :deep(.el-tag--primary) {
    background: rgba(102, 126, 234, 0.1);
    border-color: rgba(102, 126, 234, 0.2);
    color: #667eea;
  }
  :deep(.el-tag--danger) {
    background: rgba(240, 147, 251, 0.1);
    border-color: rgba(240, 147, 251, 0.2);
    color: #f093fb;
  }
  :deep(.el-tag--success) {
    background: rgba(79, 172, 254, 0.1);
    border-color: rgba(79, 172, 254, 0.2);
    color: #4facfe;
  }
}
</style>
