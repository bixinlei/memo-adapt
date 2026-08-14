<template>
  <div class="emotion-radar" ref="chartRef"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Array,
    default: () => [
      { name: '开心', value: 0 },
      { name: '悲伤', value: 0 },
      { name: '愤怒', value: 0 },
      { name: '恐惧', value: 0 },
      { name: '惊喜', value: 0 },
      { name: '厌恶', value: 0 },
      { name: '平静', value: 0 }
    ]
  },
  emotion: {
    type: String,
    default: 'neutral'
  }
})

const chartRef = ref(null)
let chart = null
let resizeObserver = null

// Emotion colors for radar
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

function initChart() {
  if (!chartRef.value) return

  if (chart) {
    chart.dispose()
  }

  chart = echarts.init(chartRef.value)
  renderChart()
}

function renderChart() {
  if (!chart) return

  const primaryColor = emotionColors[props.emotion] || emotionColors.neutral
  const indicators = props.data.map(d => ({
    name: d.name,
    max: 100,
    color: '#8a8aaa'
  }))

  const option = {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255,255,255,0.9)',
      borderColor: primaryColor,
      borderWidth: 1,
      textStyle: { color: '#1a1a2e', fontSize: 12 },
      formatter: (params) => {
        if (params.componentType === 'radar') {
          let html = `<div style="font-weight:600;margin-bottom:4px;">情绪维度</div>`
          props.data.forEach((item, i) => {
            html += `<div style="display:flex;justify-content:space-between;gap:12px;">
              <span>${item.name}</span>
              <span style="font-weight:600;">${Math.round(item.value)}%</span>
            </div>`
          })
          return html
        }
        return ''
      }
    },
    radar: {
      indicator,
      radius: '65%',
      center: ['50%', '50%'],
      shape: 'circle',
      splitNumber: 4,
      axisName: {
        color: 'var(--text-secondary)',
        fontSize: 11,
        fontWeight: 500,
        padding: [0, 0, 0, 0]
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(102, 126, 234, 0.1)',
          width: 1
        }
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(102, 126, 234, 0.02)', 'rgba(102, 126, 234, 0.04)']
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(102, 126, 234, 0.15)',
          width: 1
        }
      }
    },
    series: [{
      type: 'radar',
      data: [{
        value: props.data.map(d => d.value),
        name: '当前情绪',
        areaStyle: {
          color: {
            type: 'radial',
            x: 0.5,
            y: 0.5,
            r: 0.5,
            colorStops: [
              { offset: 0, color: primaryColor + '60' },
              { offset: 1, color: primaryColor + '05' }
            ]
          }
        },
        lineStyle: {
          color: primaryColor,
          width: 2
        },
        itemStyle: {
          color: primaryColor
        }
      }],
      animationDuration: 800,
      animationEasing: 'cubicOut'
    }]
  }

  chart.setOption(option, true)
}

// Handle resize
function setupResize() {
  if (!chartRef.value) return
  resizeObserver = new ResizeObserver(() => {
    chart?.resize()
  })
  resizeObserver.observe(chartRef.value.parentElement || chartRef.value)
}

watch(() => props.data, () => {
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
.emotion-radar {
  width: 100%;
  height: 100%;
  min-height: 280px;
}
</style>
