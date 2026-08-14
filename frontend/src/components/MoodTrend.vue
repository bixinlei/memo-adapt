<template>
  <div class="emotion-timeline" ref="chartRef"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const props = defineProps({
  history: {
    type: Array,
    default: () => []
  },
  emotion: {
    type: String,
    default: 'neutral'
  },
  height: {
    type: Number,
    default: 300
  }
})

const chartRef = ref(null)
let chart = null
let resizeObserver = null

const emotionColors = {
  happy: '#f6d365',
  sad: '#a8c0ff',
  angry: '#ff6b6b',
  fear: '#a18cd1',
  surprise: '#f093fb',
  disgust: '#4facfe',
  neutral: '#667eea',
  anxious: '#f5af19',
  calm: '#11998e'
}

const emotionOrder = ['happy', 'surprise', 'neutral', 'calm', 'sad', 'fear', 'angry', 'disgust', 'anxious']

function initChart() {
  if (!chartRef.value) return
  if (chart) chart.dispose()
  chart = echarts.init(chartRef.value)
  renderChart()
}

function renderChart() {
  if (!chart) return

  const times = props.history.slice(-50).map(h => dayjs(h.timestamp).format('HH:mm:ss'))
  const confidenceData = props.history.slice(-50).map(h => h.confidence * 100)

  // Emotion type per data point (as category)
  const emotionSeries = {}
  emotionOrder.forEach(e => {
    emotionSeries[e] = {
      name: e,
      type: 'scatter',
      data: [],
      symbolSize: (val) => Math.max(6, val[2] / 10),
      itemStyle: { color: emotionColors[e] || '#667eea' },
      emphasis: { scale: 1.5 }
    }
  })

  props.history.slice(-50).forEach((h, i) => {
    const emo = h.emotion || 'neutral'
    if (emotionSeries[emo]) {
      emotionSeries[emo].data.push([i, h.confidence * 100, h.confidence * 100])
    }
  })

  // Confidence line
  const lineData = props.history.slice(-50).map((h, i) => [i, h.confidence * 100])

  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255,255,255,0.92)',
      borderColor: 'var(--border-color)',
      borderWidth: 1,
      borderRadius: 8,
      padding: [10, 14],
      textStyle: { color: '#1a1a2e', fontSize: 12 },
      formatter: (params) => {
        const idx = params[0]?.dataIndex ?? 0
        const record = props.history.slice(-50)[idx]
        if (!record) return ''
        const emo = record.emotion || 'neutral'
        const emojiMap = {
          happy: '😊', sad: '😢', angry: '😠', fear: '😨',
          surprise: '😲', disgust: '🤢', neutral: '😐', anxious: '😰', calm: '😌'
        }
        const labelMap = {
          happy: '开心', sad: '悲伤', angry: '愤怒', fear: '恐惧',
          surprise: '惊喜', disgust: '厌恶', neutral: '平静', anxious: '焦虑', calm: '放松'
        }
        return `<div style="font-weight:600;margin-bottom:6px;font-size:13px;">
          ${emojiMap[emo] || '😐'} ${labelMap[emo] || '平静'}
        </div>
        <div>置信度: <span style="font-weight:600;">${Math.round(record.confidence * 100)}%</span></div>
        <div style="font-size:11px;color:#8a8aaa;margin-top:2px;">
          ${dayjs(record.timestamp).format('MM-DD HH:mm:ss')}
        </div>`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '8%',
      top: '6%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: times,
      boundaryGap: false,
      axisLine: {
        lineStyle: { color: 'var(--border-color)', width: 1 }
      },
      axisLabel: {
        color: 'var(--text-muted)',
        fontSize: 10,
        rotate: 30
      },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      splitLine: {
        lineStyle: {
          color: 'var(--border-color)',
          type: 'dashed',
          width: 1
        }
      },
      axisLabel: {
        color: 'var(--text-muted)',
        fontSize: 10,
        formatter: '{value}%'
      }
    },
    series: [
      {
        type: 'line',
        data: confidenceData,
        smooth: true,
        showSymbol: false,
        lineStyle: {
          color: emotionColors[props.emotion] || '#667eea',
          width: 2,
          shadowColor: 'rgba(102,126,234,0.2)',
          shadowBlur: 8
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: (emotionColors[props.emotion] || '#667eea') + '30' },
              { offset: 1, color: (emotionColors[props.emotion] || '#667eea') + '02' }
            ]
          }
        }
      }
    ],
    animationDuration: 600,
    animationEasing: 'cubicOut'
  }

  chart.setOption(option, true)
}

function setupResize() {
  if (!chartRef.value) return
  resizeObserver = new ResizeObserver(() => chart?.resize())
  resizeObserver.observe(chartRef.value.parentElement || chartRef.value)
}

watch(() => props.history, () => {
  nextTick(() => renderChart())
}, { deep: true })

watch(() => props.emotion, () => {
  nextTick(() => renderChart())
})

onMounted(() => {
  nextTick(() => {
    initChart()
    setupResize()
  })
})

onUnmounted(() => {
  if (chart) {
    chart.dispose()
    chart = null
  }
  if (resizeObserver) {
    resizeObserver.disconnect()
  }
})
</script>

<style lang="scss" scoped>
.emotion-timeline {
  width: 100%;
  height: v-bind('`${height}px`');
  min-height: 200px;
}
</style>
