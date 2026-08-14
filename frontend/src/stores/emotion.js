// Author: bixinlei
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { emotionAPI } from '@/api'

// ===== bxl 工具函数（自己写的）=====
// 从 emotionScores 里挑出得分最高的那个情绪，返回中文标签
export function bxl_pick_top_emotion(scores) {
  if (!scores || typeof scores !== 'object') return 'neutral'
  let top = 'neutral'
  let max = -1
  for (const key in scores) {
    if (scores[key] > max) {
      max = scores[key]
      top = key
    }
  }
  return top
}

// 把 0~1 的置信度转成百分比文字，用于界面展示
export function bxl_percent_text(conf) {
  const n = Number(conf) || 0
  return Math.round(Math.max(0, Math.min(1, n)) * 100) + '%'
}

export const useEmotionStore = defineStore('emotion', () => {
  // State
  const currentEmotion = ref('neutral')
  const emotionScores = ref({
    happy: 0,
    sad: 0,
    angry: 0,
    fear: 0,
    surprise: 0,
    disgust: 0,
    neutral: 1
  })
  const confidence = ref(0)
  const history = ref([])
  const modalities = ref({
    face: { confidence: 0, emotion: 'neutral' },
    voice: { confidence: 0, emotion: 'neutral' },
    text: { confidence: 0, emotion: 'neutral' }
  })
  const statistics = ref({
    total_records: 0,
    dominant_emotion: 'neutral',
    emotion_distribution: {},
    average_confidence: 0,
    daily_counts: []
  })
  const connected = ref(false)
  const loading = ref(false)

  // WebSocket
  let ws = null
  let reconnectTimer = null
  let heartbeatTimer = null

  // Getters
  const currentEmotionInfo = computed(() => {
    const info = {
      happy: { emoji: '😊', label: '开心', color: '#f6d365', gradient: 'linear-gradient(135deg, #f6d365 0%, #fda085 100%)' },
      sad: { emoji: '😢', label: '悲伤', color: '#a8c0ff', gradient: 'linear-gradient(135deg, #a8c0ff 0%, #3f2b96 100%)' },
      angry: { emoji: '😠', label: '愤怒', color: '#ff6b6b', gradient: 'linear-gradient(135deg, #ff6b6b 0%, #c0392b 100%)' },
      fear: { emoji: '😨', label: '恐惧', color: '#a18cd1', gradient: 'linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)' },
      surprise: { emoji: '😲', label: '惊喜', color: '#f093fb', gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' },
      disgust: { emoji: '🤢', label: '厌恶', color: '#4facfe', gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' },
      neutral: { emoji: '😐', label: '平静', color: '#667eea', gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
      anxious: { emoji: '😰', label: '焦虑', color: '#f5af19', gradient: 'linear-gradient(135deg, #f5af19 0%, #f12711 100%)' },
      calm: { emoji: '😌', label: '放松', color: '#11998e', gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)' }
    }
    return info[currentEmotion.value] || info.neutral
  })

  const radarData = computed(() => {
    return [
      { name: '开心', value: emotionScores.value.happy * 100 },
      { name: '悲伤', value: emotionScores.value.sad * 100 },
      { name: '愤怒', value: emotionScores.value.angry * 100 },
      { name: '恐惧', value: emotionScores.value.fear * 100 },
      { name: '惊喜', value: emotionScores.value.surprise * 100 },
      { name: '厌恶', value: emotionScores.value.disgust * 100 },
      { name: '平静', value: emotionScores.value.neutral * 100 }
    ]
  })

  // Actions
  function connectWebSocket() {
    const token = localStorage.getItem('token')
    if (!token) return

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.hostname || 'localhost'

    // Use Vite proxy: connect via the dev server
    ws = new WebSocket(`/api/emotion/ws`)

    ws.onopen = () => {
      connected.value = true
      startHeartbeat()
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        handleEmotionData(data)
      } catch (e) {
        console.error('Failed to parse WebSocket data:', e)
      }
    }

    ws.onclose = () => {
      connected.value = false
      stopHeartbeat()
      scheduleReconnect()
    }

    ws.onerror = () => {
      connected.value = false
    }
  }

  function disconnectWebSocket() {
    if (ws) {
      ws.close()
      ws = null
    }
    clearTimeout(reconnectTimer)
    stopHeartbeat()
  }

  function startHeartbeat() {
    heartbeatTimer = setInterval(() => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: 'ping' }))
      }
    }, 30000)
  }

  function stopHeartbeat() {
    clearInterval(heartbeatTimer)
  }

  function scheduleReconnect() {
    clearTimeout(reconnectTimer)
    reconnectTimer = setTimeout(() => {
      connectWebSocket()
    }, 5000)
  }

  function handleEmotionData(data) {
    if (data.emotion) {
      currentEmotion.value = data.emotion
    }
    if (data.scores) {
      emotionScores.value = data.scores
    }
    if (data.confidence !== undefined) {
      confidence.value = data.confidence
    }
    if (data.modalities) {
      modalities.value = data.modalities
    }
    if (data.timestamp) {
      history.value.push({
        emotion: data.emotion || currentEmotion.value,
        scores: data.scores || emotionScores.value,
        confidence: data.confidence || confidence.value,
        timestamp: data.timestamp,
        id: Date.now()
      })
      // Keep last 200 entries
      if (history.value.length > 200) {
        history.value = history.value.slice(-200)
      }
    }
  }

  async function fetchHistory(params = {}) {
    loading.value = true
    try {
      const res = await emotionAPI.getHistory(params)
      history.value = res.data.records || res.data
      statistics.value = res.data.statistics || statistics.value
      return res.data
    } catch (e) {
      console.error('Failed to fetch history:', e)
      throw e
    } finally {
      loading.value = false
    }
  }

  async function analyzeText(text) {
    loading.value = true
    try {
      const res = await emotionAPI.analyzeText({ text })
      handleEmotionData(res.data)
      return res.data
    } catch (e) {
      console.error('Text analysis failed:', e)
      throw e
    } finally {
      loading.value = false
    }
  }

  async function fetchStatistics(params = {}) {
    try {
      const res = await emotionAPI.getStatistics(params)
      statistics.value = res.data
      return res.data
    } catch (e) {
      console.error('Failed to fetch statistics:', e)
      throw e
    }
  }

  async function exportData(params = {}) {
    try {
      const res = await emotionAPI.exportData(params)
      return res
    } catch (e) {
      console.error('Export failed:', e)
      throw e
    }
  }

  const visualData = ref({})

  async function fetchVisualData(emotion = null) {
    try {
      const res = await emotionAPI.getVisualData(emotion)
      visualData.value = res.data
      return res.data
    } catch (e) {
      console.error('Failed to fetch visual data:', e)
    }
  }

  return {
    currentEmotion,
    emotionScores,
    confidence,
    history,
    modalities,
    statistics,
    connected,
    loading,
    currentEmotionInfo,
    radarData,
    visualData,
    connectWebSocket,
    disconnectWebSocket,
    fetchHistory,
    analyzeText,
    fetchStatistics,
    exportData,
    fetchVisualData,
  }
})
