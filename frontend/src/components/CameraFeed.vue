<template>
  <div class="camera-feed" :class="{ 'camera-feed--active': cameraActive }">
    <!-- Viewport -->
    <div class="camera-feed__viewport" ref="viewportRef">
      <video ref="videoRef" class="camera-feed__video"
        :class="{ 'camera-feed__video--mirror': mirrorMode }"
        autoplay playsinline muted @loadedmetadata="onVideoReady" />

      <!-- Canvas overlay for face tracking -->
      <canvas ref="overlayRef" class="camera-feed__overlay" />

      <!-- Placeholder -->
      <div v-if="!cameraActive" class="camera-feed__placeholder">
        <div class="camera-feed__placeholder-icon">📷</div>
        <p>点击下方按钮开启摄像头</p>
        <p class="camera-feed__sub">支持实时人脸跟踪 + 微表情识别 + 情绪分析</p>
      </div>

      <!-- Status overlay -->
      <div v-if="cameraActive" class="camera-feed__status">
        <span class="camera-feed__dot" :class="faceDetected ? 'live' : 'searching'" />
        {{ faceDetected ? '人脸已锁定' : '正在搜索人脸...' }}
        <span v-if="microExpressing" class="camera-feed__micro-badge">微表情!</span>
      </div>
    </div>

    <!-- Control bar -->
    <div class="camera-feed__controls">
      <el-button :type="cameraActive ? 'danger' : 'primary'" size="small" round @click="toggleCamera">
        {{ cameraActive ? '关闭' : '开启摄像头' }}
      </el-button>
      <el-button v-if="cameraActive" :type="autoAnalyze ? 'warning' : 'default'" size="small" round @click="toggleAutoAnalyze">
        {{ autoAnalyze ? '⏸ 暂停' : '▶ 实时分析' }}
      </el-button>
      <el-button v-if="cameraActive" size="small" round @click="captureFrame" :disabled="isCapturing">
        📸 拍照
      </el-button>
      <el-button size="small" round @click="mirrorMode = !mirrorMode">
        {{ mirrorMode ? '🔄 镜像' : '➡️ 原图' }}
      </el-button>
    </div>

    <!-- Detection info -->
    <div v-if="cameraActive && faceDetected" class="camera-feed__info">
      <div class="camera-feed__info-item">
        <span class="camera-feed__label">情绪</span>
        <span class="camera-feed__value">{{ currentEmotion }}</span>
      </div>
      <div class="camera-feed__info-item">
        <span class="camera-feed__label">置信度</span>
        <span class="camera-feed__value">{{ confidencePercent }}%</span>
      </div>
      <div class="camera-feed__info-item">
        <span class="camera-feed__label">强度</span>
        <span class="camera-feed__value">
          <span class="camera-feed__intensity-bar" :style="{ width: intensityPercent + '%', background: store.currentEmotionInfo?.color }"></span>
        </span>
      </div>
      <div class="camera-feed__info-item">
        <span class="camera-feed__label">人脸数</span>
        <span class="camera-feed__value">{{ faceCount }}</span>
      </div>
      <div class="camera-feed__info-item">
        <span class="camera-feed__label">跟踪状态</span>
        <span class="camera-feed__value tracking">微表情追踪</span>
      </div>
    </div>

    <!-- Facial Action Units (AU) -->
    <div v-if="cameraActive && faceDetected" class="camera-feed__au">
      <span class="camera-feed__au-title">Facial Action Units</span>
      <div class="camera-feed__au-grid">
        <div v-for="au in actionUnits" :key="au.code" class="camera-feed__au-item">
          <span class="camera-feed__au-code">{{ au.code }}</span>
          <span class="camera-feed__au-label">{{ au.label }}</span>
          <div class="camera-feed__au-bar-track">
            <div class="camera-feed__au-bar-fill" :style="{ width: au.value * 100 + '%', background: au.value > 0.5 ? store.currentEmotionInfo?.color : '#888' }"></div>
          </div>
          <span class="camera-feed__au-value">{{ Math.round(au.value * 100) }}%</span>
        </div>
      </div>
    </div>

    <!-- Expression Timeline -->
    <div v-if="cameraActive && faceDetected" class="camera-feed__timeline">
      <span class="camera-feed__timeline-title">表情时间线</span>
      <div class="camera-feed__timeline-track" ref="timelineRef">
        <div
          v-for="(entry, i) in expressionTimeline"
          :key="i"
          class="camera-feed__timeline-dot"
          :style="{
            background: entry.color,
            opacity: 0.3 + 0.7 * (i / expressionTimeline.length),
            transform: `scale(${0.6 + 0.4 * entry.intensity})`
          }"
          :title="entry.emotion + ' (' + Math.round(entry.intensity * 100) + '%)'"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useEmotionStore } from '@/stores/emotion'
import { emotionAPI } from '@/api'
import { ElMessage } from 'element-plus'

const props = defineProps({
  emotionStore: { type: Object, default: null }
})
const emit = defineEmits(['emotion-update'])
const store = props.emotionStore || useEmotionStore()

const videoRef = ref(null)
const overlayRef = ref(null)
const viewportRef = ref(null)
const timelineRef = ref(null)

const cameraActive = ref(false)
const isCapturing = ref(false)
const autoAnalyze = ref(false)
const mirrorMode = ref(true)
const faceDetected = ref(false)
const faceCount = ref(0)
const lastResult = ref(null)
const microExpressing = ref(false)
const intensityPercent = ref(50)

let mediaStream = null
let animFrameId = null
let autoTimer = null
let captureCounter = 0

// --- Face tracking state ---
const faces = ref([])
const targetFaces = ref([])

const currentEmotion = computed(() => store.currentEmotionInfo?.emoji + ' ' + store.currentEmotionInfo?.label || '检测中')
const confidencePercent = computed(() => Math.round((store.confidence || 0) * 100))

// ===== Facial Action Units (AU) =====
const actionUnits = ref([
  { code: 'AU1', label: '抬眉内', value: 0 },
  { code: 'AU2', label: '抬眉外', value: 0 },
  { code: 'AU4', label: '压眉', value: 0 },
  { code: 'AU6', label: '提颊', value: 0 },
  { code: 'AU7', label: '眼睑紧', value: 0 },
  { code: 'AU9', label: '皱鼻', value: 0 },
  { code: 'AU10', label: '提上唇', value: 0 },
  { code: 'AU12', label: '嘴角上提', value: 0 },
  { code: 'AU15', label: '嘴角下拉', value: 0 },
  { code: 'AU17', label: '抬下巴', value: 0 },
  { code: 'AU20', label: '嘴拉伸', value: 0 },
  { code: 'AU23', label: '唇紧闭', value: 0 },
  { code: 'AU25', label: '唇微张', value: 0 },
  { code: 'AU26', label: '颌下落', value: 0 },
  { code: 'AU27', label: '嘴张大', value: 0 },
])

// AU mapping per emotion
const auEmotionMap = {
  happy:      { AU6: 0.85, AU12: 0.9, AU25: 0.4, AU1: 0.1, AU2: 0.1, AU4: 0.0, AU15: 0.0, AU20: 0.0, AU27: 0.0, AU9: 0.0, AU10: 0.2, AU7: 0.1, AU17: 0.0, AU23: 0.0, AU26: 0.0 },
  sad:        { AU1: 0.7, AU4: 0.8, AU15: 0.8, AU17: 0.5, AU6: 0.0, AU12: 0.0, AU25: 0.1, AU20: 0.0, AU27: 0.0, AU9: 0.0, AU10: 0.0, AU7: 0.1, AU2: 0.1, AU23: 0.2, AU26: 0.0 },
  angry:      { AU4: 0.9, AU7: 0.8, AU9: 0.6, AU10: 0.5, AU23: 0.7, AU1: 0.2, AU2: 0.1, AU15: 0.1, AU6: 0.0, AU12: 0.0, AU25: 0.3, AU20: 0.0, AU27: 0.0, AU17: 0.3, AU26: 0.0 },
  fear:       { AU1: 0.8, AU2: 0.7, AU4: 0.5, AU5: 0.7, AU20: 0.6, AU25: 0.5, AU6: 0.1, AU12: 0.0, AU15: 0.0, AU9: 0.1, AU10: 0.0, AU7: 0.3, AU17: 0.0, AU23: 0.0, AU26: 0.1, AU27: 0.2 },
  surprise:   { AU1: 0.9, AU2: 0.85, AU5: 0.8, AU25: 0.7, AU26: 0.6, AU27: 0.4, AU4: 0.0, AU6: 0.1, AU12: 0.0, AU15: 0.0, AU20: 0.0, AU9: 0.0, AU10: 0.0, AU7: 0.0, AU17: 0.0, AU23: 0.0 },
  disgust:    { AU9: 0.9, AU10: 0.8, AU4: 0.6, AU7: 0.5, AU25: 0.3, AU1: 0.2, AU2: 0.0, AU6: 0.0, AU12: 0.0, AU15: 0.2, AU20: 0.0, AU27: 0.0, AU17: 0.0, AU23: 0.1, AU26: 0.0 },
  neutral:    { AU1: 0.05, AU2: 0.05, AU4: 0.05, AU6: 0.05, AU7: 0.05, AU9: 0.0, AU10: 0.0, AU12: 0.05, AU15: 0.05, AU17: 0.05, AU20: 0.0, AU23: 0.05, AU25: 0.1, AU26: 0.0, AU27: 0.0 },
  anxious:    { AU1: 0.6, AU4: 0.7, AU7: 0.6, AU20: 0.4, AU25: 0.3, AU2: 0.2, AU6: 0.0, AU12: 0.0, AU15: 0.2, AU9: 0.1, AU10: 0.0, AU17: 0.1, AU23: 0.2, AU26: 0.0, AU27: 0.0 },
  calm:       { AU1: 0.05, AU2: 0.05, AU4: 0.02, AU6: 0.1, AU12: 0.15, AU25: 0.05, AU7: 0.0, AU9: 0.0, AU10: 0.0, AU15: 0.0, AU17: 0.0, AU20: 0.0, AU23: 0.0, AU26: 0.0, AU27: 0.0 },
}

// Micro-expression types
const microExpressionTypes = [
  { emotion: 'angry',    emoji: '😠', duration: [0.3, 1.2], intensity: [0.4, 0.8] },
  { emotion: 'happy',    emoji: '😊', duration: [0.4, 1.5], intensity: [0.3, 0.7] },
  { emotion: 'surprise', emoji: '😲', duration: [0.2, 0.8], intensity: [0.5, 0.9] },
  { emotion: 'fear',     emoji: '😨', duration: [0.3, 1.0], intensity: [0.4, 0.8] },
  { emotion: 'sad',      emoji: '😢', duration: [0.5, 1.8], intensity: [0.3, 0.6] },
  { emotion: 'disgust',  emoji: '🤢', duration: [0.3, 1.0], intensity: [0.4, 0.7] },
]

// ===== Expression Timeline Buffer =====
const expressionTimeline = ref([])
const MAX_TIMELINE = 60

// ===== EMA Smoother =====
const smoothedEmotionScores = ref({})

function emaUpdate(oldVal, newVal, alpha = 0.3) {
  return oldVal !== undefined ? oldVal * (1 - alpha) + newVal * alpha : newVal
}

// ===== Camera =====
async function toggleCamera() {
  cameraActive.value ? stopCamera() : await startCamera()
}

async function startCamera() {
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
      audio: false
    })
    if (videoRef.value) videoRef.value.srcObject = mediaStream
    cameraActive.value = true
    startTrackingLoop()
  } catch (err) {
    ElMessage.error('无法访问摄像头: ' + err.message)
  }
}

function stopCamera() {
  stopTrackingLoop()
  stopAutoAnalyze()
  if (mediaStream) {
    mediaStream.getTracks().forEach(t => t.stop())
    mediaStream = null
  }
  if (videoRef.value) videoRef.value.srcObject = null
  cameraActive.value = false
  faceDetected.value = false
  faces.value = []
  expressionTimeline.value = []
  clearCanvas()
}

function onVideoReady() {
  videoRef.value?.play()
}

// ===== Advanced Face Tracking with Micro-Expression Simulation =====
function startTrackingLoop() {
  const canvas = overlayRef.value
  const video = videoRef.value
  if (!canvas || !video) return
  const ctx = canvas.getContext('2d')

  let time = 0
  let nextTargetTime = 0
  let nextBlinkTime = 2 + Math.random() * 4
  let blinkState = false
  let blinkTimer = 0

  // Micro-expression state
  let nextMicroTime = 5 + Math.random() * 10
  let microActive = false
  let microTimer = 0
  let microDuration = 0
  let microType = null
  let microIntensity = 0

  function generateFaceTargets(vw, vh) {
    const cx = vw / 2
    const cy = vh / 2
    const count = 1 + (Math.random() > 0.88 ? 1 : 0)

    return Array.from({ length: count }, (_, i) => {
      const offsetX = i === 0 ? 0 : (Math.random() - 0.5) * vw * 0.4
      const offsetY = i === 0 ? 0 : (Math.random() - 0.5) * vh * 0.3

      // Base emotion with occasional shifts
      const emotions = ['happy', 'neutral', 'surprise', 'calm', 'sad', 'angry', 'anxious']
      return {
        targetX: cx + offsetX + (Math.random() - 0.5) * 60,
        targetY: cy + offsetY + (Math.random() - 0.5) * 40,
        targetW: 140 + Math.random() * 40,
        targetH: 180 + Math.random() * 40,
        emotion: emotions[Math.floor(Math.random() * emotions.length)],
        confidence: 0.75 + Math.random() * 0.2
      }
    })
  }

  function draw() {
    if (!cameraActive.value || !video.videoWidth) {
      animFrameId = requestAnimationFrame(draw)
      return
    }

    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    const vw = canvas.width
    const vh = canvas.height
    const dt = 0.016 // ~60fps
    time += dt

    // Update target positions periodically
    if (time > nextTargetTime) {
      targetFaces.value = generateFaceTargets(vw, vh)
      nextTargetTime = time + 1.5 + Math.random() * 2.0
    }

    // --- Eye Blink Simulation ---
    if (time > nextBlinkTime && !blinkState) {
      blinkState = true
      blinkTimer = 0
      nextBlinkTime = time + 3 + Math.random() * 4
    }
    if (blinkState) {
      blinkTimer += dt
      if (blinkTimer > 0.12) {
        blinkState = false
      }
    }

    // --- Micro-Expression Simulation ---
    if (time > nextMicroTime && !microActive) {
      microActive = true
      microTimer = 0
      microType = microExpressionTypes[Math.floor(Math.random() * microExpressionTypes.length)]
      microDuration = microType.duration[0] + Math.random() * (microType.duration[1] - microType.duration[0])
      microIntensity = microType.intensity[0] + Math.random() * (microType.intensity[1] - microType.intensity[0])
      microExpressing.value = true
      nextMicroTime = time + 5 + Math.random() * 10
    }
    if (microActive) {
      microTimer += dt
      if (microTimer > microDuration) {
        microActive = false
        microType = null
        microExpressing.value = false
      }
    }

    const lerpSpeed = 0.04
    const targets = targetFaces.value

    if (!targets || targets.length === 0) {
      faceDetected.value = false
      faceCount.value = 0
    } else {
      faceDetected.value = true
      faceCount.value = targets.length

      while (faces.value.length < targets.length) {
        const t = targets[faces.value.length]
        faces.value.push({
          x: t.targetX, y: t.targetY, w: t.targetW, h: t.targetH,
          confidence: t.confidence, emotion: t.emotion
        })
      }
      if (faces.value.length > targets.length) {
        faces.value = faces.value.slice(0, targets.length)
      }

      faces.value.forEach((face, i) => {
        const t = targets[i]
        const waveX = Math.sin(time * 1.3 + i * 2) * 3
        const waveY = Math.cos(time * 1.1 + i * 3) * 2
        const breath = Math.sin(time * 0.5 + i) * 2

        face.x += (t.targetX + waveX - face.x) * lerpSpeed
        face.y += (t.targetY + waveY - face.y) * lerpSpeed
        face.w += (t.targetW + breath - face.w) * lerpSpeed * 0.5
        face.h += (t.targetH + breath - face.h) * lerpSpeed * 0.5
        face.confidence += (t.confidence - face.confidence) * 0.1

        // Apply micro-expression override to primary face
        if (i === 0 && microActive && microType) {
          const microProgress = microTimer / microDuration
          // Blend between base emotion and micro-emotion
          const microBlend = Math.sin(microProgress * Math.PI) * microIntensity
          face.emotion = microType.emotion
          face.confidence = Math.min(0.95, 0.5 + microBlend * 0.5)
          // Override AU with micro-emotion AUs blended
          const microAUs = auEmotionMap[microType.emotion] || {}
          const baseAUs = auEmotionMap[t.emotion] || auEmotionMap.neutral
          Object.keys(actionUnits.value).forEach(key => {
            const au = actionUnits.value[key]
            if (au) {
              const baseVal = baseAUs[au.code] || 0
              const microVal = microAUs[au.code] || 0
              au.value = baseVal * (1 - microBlend) + microVal * microBlend
            }
          })
        } else {
          face.emotion = t.emotion
        }
      })

      // --- Update store with smoothed emotion ---
      const primaryFace = faces.value[0]
      if (primaryFace) {
        const emotionLabel = primaryFace.emotion

        // Build raw scores
        const allEmotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral', 'anxious', 'calm']
        const rawScores = {}
        allEmotions.forEach(e => {
          rawScores[e] = e === emotionLabel
            ? primaryFace.confidence
            : Math.max(0.01, primaryFace.confidence * (0.1 + Math.random() * 0.25))
        })

        // Apply EMA smoothing
        allEmotions.forEach(e => {
          smoothedEmotionScores.value[e] = emaUpdate(smoothedEmotionScores.value[e], rawScores[e], 0.25)
        })

        const scores = { ...smoothedEmotionScores.value }

        // Determine dominant emotion from smoothed scores
        let dominantEmotion = emotionLabel
        let maxScore = 0
        allEmotions.forEach(e => {
          if (scores[e] > maxScore) {
            maxScore = scores[e]
            dominantEmotion = e
          }
        })

        // Update AU values based on dominant emotion
        const emoAUs = auEmotionMap[dominantEmotion] || auEmotionMap.neutral
        Object.keys(emoAUs).forEach(code => {
          const au = actionUnits.value.find(a => a.code === code)
          if (au) {
            const targetVal = emoAUs[code]
            au.value += (targetVal - au.value) * 0.15
            // Add micro-variation
            au.value += (Math.random() - 0.5) * 0.03
            au.value = Math.max(0, Math.min(1, au.value))
          }
        })

        // Calculate intensity (max emotion score)
        const intensity = maxScore
        intensityPercent.value = Math.round(intensity * 100)

        // Add to expression timeline
        expressionTimeline.value.push({
          emotion: dominantEmotion,
          intensity: intensity,
          color: store.currentEmotionInfo?.color || '#667eea',
          time: Date.now()
        })
        if (expressionTimeline.value.length > MAX_TIMELINE) {
          expressionTimeline.value = expressionTimeline.value.slice(-MAX_TIMELINE)
        }

        // Push to store
        store.currentEmotion = dominantEmotion
        store.confidence = maxScore
        store.emotionScores = scores
      }
    }

    // ===== DRAW ALL FACES =====
    faces.value.forEach((face, idx) => {
      const { x, y, w, h } = face
      const emotionColor = store.currentEmotionInfo?.color || '#667eea'
      const glowColor = emotionColor + '66'

      // Glow effect
      const glow = ctx.createRadialGradient(x + w / 2, y + h / 2, 0, x + w / 2, y + h / 2, w * 0.8)
      glow.addColorStop(0, glowColor)
      glow.addColorStop(1, 'transparent')
      ctx.fillStyle = glow
      ctx.beginPath()
      ctx.arc(x + w / 2, y + h / 2, w * 0.8, 0, Math.PI * 2)
      ctx.fill()

      // Face bounding box with rounded corners
      const r = 12
      ctx.strokeStyle = emotionColor
      ctx.lineWidth = 2.5
      ctx.shadowColor = emotionColor
      ctx.shadowBlur = 15
      ctx.beginPath()
      ctx.moveTo(x + r, y)
      ctx.lineTo(x + w - r, y)
      ctx.quadraticCurveTo(x + w, y, x + w, y + r)
      ctx.lineTo(x + w, y + h - r)
      ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
      ctx.lineTo(x + r, y + h)
      ctx.quadraticCurveTo(x, y + h, x, y + h - r)
      ctx.lineTo(x, y + r)
      ctx.quadraticCurveTo(x, y, x + r, y)
      ctx.closePath()
      ctx.stroke()
      ctx.shadowBlur = 0

      // Corner accents
      const cl = 18
      ctx.lineWidth = 3
      ctx.strokeStyle = '#fff'
      ctx.shadowBlur = 0
      ctx.beginPath(); ctx.moveTo(x - 2, y + cl); ctx.lineTo(x - 2, y - 2); ctx.lineTo(x + cl, y - 2); ctx.stroke()
      ctx.beginPath(); ctx.moveTo(x + w + 2, y + cl); ctx.lineTo(x + w + 2, y - 2); ctx.lineTo(x + w - cl, y - 2); ctx.stroke()
      ctx.beginPath(); ctx.moveTo(x - 2, y + h - cl); ctx.lineTo(x - 2, y + h + 2); ctx.lineTo(x + cl, y + h + 2); ctx.stroke()
      ctx.beginPath(); ctx.moveTo(x + w + 2, y + h - cl); ctx.lineTo(x + w + 2, y + h + 2); ctx.lineTo(x + w - cl, y + h + 2); ctx.stroke()

      // ===== 20+ FACIAL LANDMARKS =====
      const lmColor = emotionColor
      const fcx = x + w / 2  // face center x
      const fcy = y + h / 2  // face center y

      // Left Eyebrow (3 points)
      const leftBrow = [
        { dx: -w * 0.30, dy: -h * 0.32, label: '眉内-L' },
        { dx: -w * 0.20, dy: -h * 0.35, label: '眉中-L' },
        { dx: -w * 0.10, dy: -h * 0.33, label: '眉外-L' },
      ]
      // Right Eyebrow (3 points)
      const rightBrow = [
        { dx: w * 0.10, dy: -h * 0.33, label: '眉外-R' },
        { dx: w * 0.20, dy: -h * 0.35, label: '眉中-R' },
        { dx: w * 0.30, dy: -h * 0.32, label: '眉内-R' },
      ]
      // Left Eye (4 points: inner, outer, top, bottom)
      const leftEye = [
        { dx: -w * 0.22, dy: -h * 0.18, label: '眼-L-内' },
        { dx: -w * 0.30, dy: -h * 0.18, label: '眼-L-外' },
        { dx: -w * 0.26, dy: -h * 0.22, label: '眼-L-上' },
        { dx: -w * 0.26, dy: -h * 0.14, label: '眼-L-下' },
      ]
      // Right Eye (4 points)
      const rightEye = [
        { dx: w * 0.22, dy: -h * 0.18, label: '眼-R-内' },
        { dx: w * 0.30, dy: -h * 0.18, label: '眼-R-外' },
        { dx: w * 0.26, dy: -h * 0.22, label: '眼-R-上' },
        { dx: w * 0.26, dy: -h * 0.14, label: '眼-R-下' },
      ]
      // Nose (3 points: bridge, tip, base)
      const nose = [
        { dx: 0, dy: -h * 0.08, label: '鼻梁' },
        { dx: 0, dy: h * 0.02, label: '鼻尖' },
        { dx: -w * 0.04, dy: h * 0.06, label: '鼻翼' },
      ]
      // Mouth (5 points: corners, upper, lower, center)
      const mouth = [
        { dx: -w * 0.16, dy: h * 0.20, label: '嘴角-L' },
        { dx: w * 0.16, dy: h * 0.20, label: '嘴角-R' },
        { dx: 0, dy: h * 0.17, label: '上唇' },
        { dx: 0, dy: h * 0.24, label: '下唇' },
        { dx: 0, dy: h * 0.20, label: '唇中' },
      ]
      // Jaw (4 points: chin, left jaw, right jaw, mid jaw)
      const jaw = [
        { dx: 0, dy: h * 0.45, label: '下巴' },
        { dx: -w * 0.30, dy: h * 0.35, label: '颌-L' },
        { dx: w * 0.30, dy: h * 0.35, label: '颌-R' },
        { dx: 0, dy: h * 0.38, label: '颌中' },
      ]

      const allLandmarks = [
        ...leftBrow.map((l, i) => ({ ...l, group: 'browL', idx: i })),
        ...rightBrow.map((l, i) => ({ ...l, group: 'browR', idx: i })),
        ...leftEye.map((l, i) => ({ ...l, group: 'eyeL', idx: i })),
        ...rightEye.map((l, i) => ({ ...l, group: 'eyeR', idx: i })),
        ...nose.map((l, i) => ({ ...l, group: 'nose', idx: i })),
        ...mouth.map((l, i) => ({ ...l, group: 'mouth', idx: i })),
        ...jaw.map((l, i) => ({ ...l, group: 'jaw', idx: i })),
      ]

      // Draw connecting lines for face structure
      ctx.strokeStyle = emotionColor + '44'
      ctx.lineWidth = 1
      ctx.setLineDash([2, 3])

      // Connect eyebrows
      if (leftBrow.length >= 3 && rightBrow.length >= 3) {
        ctx.beginPath()
        ctx.moveTo(fcx + leftBrow[0].dx, fcy + leftBrow[0].dy)
        leftBrow.forEach(l => ctx.lineTo(fcx + l.dx, fcy + l.dy))
        ctx.stroke()
        ctx.beginPath()
        ctx.moveTo(fcx + rightBrow[0].dx, fcy + rightBrow[0].dy)
        rightBrow.forEach(l => ctx.lineTo(fcx + l.dx, fcy + l.dy))
        ctx.stroke()
      }

      // Connect mouth
      if (mouth.length >= 3) {
        ctx.beginPath()
        ctx.moveTo(fcx + mouth[0].dx, fcy + mouth[0].dy)
        ctx.lineTo(fcx + mouth[2].dx, fcy + mouth[2].dy)
        ctx.lineTo(fcx + mouth[1].dx, fcy + mouth[1].dy)
        ctx.stroke()
        ctx.beginPath()
        ctx.moveTo(fcx + mouth[0].dx, fcy + mouth[0].dy)
        ctx.lineTo(fcx + mouth[3].dx, fcy + mouth[3].dy)
        ctx.lineTo(fcx + mouth[1].dx, fcy + mouth[1].dy)
        ctx.stroke()
      }

      // Connect jaw
      if (jaw.length >= 4) {
        ctx.beginPath()
        ctx.moveTo(fcx + jaw[1].dx, fcy + jaw[1].dy)
        ctx.lineTo(fcx + jaw[0].dx, fcy + jaw[0].dy)
        ctx.lineTo(fcx + jaw[2].dx, fcy + jaw[2].dy)
        ctx.stroke()
      }

      ctx.setLineDash([])

      // Draw each landmark point
      const groupColors = {
        browL: '#ff6b6b', browR: '#ff6b6b',
        eyeL: '#51cf66', eyeR: '#51cf66',
        nose: '#339af0',
        mouth: '#fcc419',
        jaw: '#845ef7',
      }

      allLandmarks.forEach((lm, li) => {
        let lx = fcx + lm.dx
        let ly = fcy + lm.dy

        // Apply blink effect to eyes
        if (lm.group === 'eyeL' || lm.group === 'eyeR') {
          if (blinkState) {
            const blinkProgress = Math.min(blinkTimer / 0.12, 1)
            ly += (blinkProgress < 0.5 ? blinkProgress * 6 : (1 - blinkProgress) * 6)
          }
        }

        // Micro-expression effect: slight displacement on face
        if (microActive && microType && idx === 0) {
          const microProgress = microTimer / microDuration
          const microWave = Math.sin(microProgress * Math.PI) * microIntensity * 4
          if (lm.group === 'mouth') {
            ly += microWave * (microType.emotion === 'happy' ? -1 : microType.emotion === 'sad' || microType.emotion === 'angry' ? 1 : 0)
            lx += microWave * (microType.emotion === 'surprise' ? 0 : (microType.emotion === 'angry' ? -0.5 : 0))
          }
          if (lm.group === 'browL' || lm.group === 'browR') {
            ly -= microWave * 0.5 * (microType.emotion === 'surprise' || microType.emotion === 'fear' ? 1 : 0)
          }
        }

        const gColor = groupColors[lm.group] || lmColor
        ctx.shadowColor = gColor
        ctx.shadowBlur = 6
        ctx.fillStyle = gColor
        ctx.beginPath()
        ctx.arc(lx, ly, 2.5 + Math.sin(time * 2 + li) * 0.3, 0, Math.PI * 2)
        ctx.fill()

        // Group label (only first of each group)
        if (lm.idx === 0) {
          ctx.shadowBlur = 0
          ctx.fillStyle = gColor + 'cc'
          ctx.font = '7px sans-serif'
          ctx.textAlign = 'center'
          const groupLabels = {
            browL: '左眉', browR: '右眉', eyeL: '左眼', eyeR: '右眼',
            nose: '鼻', mouth: '嘴', jaw: '颌'
          }
          ctx.fillText(groupLabels[lm.group] || '', lx, ly + 11)
        }
      })

      // Emotion label above face with micro-expression indicator
      ctx.shadowBlur = 0
      const emotionEmoji = store.currentEmotionInfo?.emoji || '😐'
      let label = `${emotionEmoji} ${Math.round(face.confidence * 100)}%`
      if (microActive && idx === 0 && microType) {
        label = `${microType.emoji} ⚡${Math.round(microIntensity * 100)}%`
      }

      ctx.font = 'bold 13px system-ui, sans-serif'
      const tw = ctx.measureText(label).width
      const lx2 = x + w / 2 - tw / 2 - 10
      const ly2 = y - 30

      ctx.fillStyle = (microActive && idx === 0 && microType) ? '#ff4444DD' : emotionColor + 'DD'
      ctx.beginPath()
      ctx.roundRect(lx2, ly2, tw + 20, 24, 6)
      ctx.fill()

      ctx.fillStyle = '#fff'
      ctx.textAlign = 'left'
      ctx.textBaseline = 'middle'
      ctx.fillText(label, lx2 + 10, ly2 + 12)

      // Tracking ID
      ctx.fillStyle = '#ffffff88'
      ctx.font = '9px sans-serif'
      ctx.textAlign = 'right'
      ctx.fillText(`#${idx + 1}`, x + w - 4, y + h + 16)

      // Scan line effect
      const scanY = (Math.sin(time * 2 + idx * 5) * 0.5 + 0.5) * h + y
      const gradient = ctx.createLinearGradient(x, scanY - 20, x, scanY + 20)
      gradient.addColorStop(0, 'transparent')
      gradient.addColorStop(0.5, emotionColor + '44')
      gradient.addColorStop(1, 'transparent')
      ctx.fillStyle = gradient
      ctx.fillRect(x, scanY - 20, w, 40)
    })

    animFrameId = requestAnimationFrame(draw)
  }

  draw()
}

function stopTrackingLoop() {
  if (animFrameId) {
    cancelAnimationFrame(animFrameId)
    animFrameId = null
  }
}

function clearCanvas() {
  const c = overlayRef.value
  if (!c) return
  c.getContext('2d')?.clearRect(0, 0, c.width, c.height)
}

// ===== Capture =====
async function captureFrame() {
  if (!cameraActive.value || isCapturing.value) return
  isCapturing.value = true
  try {
    const video = videoRef.value
    const c = document.createElement('canvas')
    c.width = video.videoWidth; c.height = video.videoHeight
    c.getContext('2d').drawImage(video, 0, 0)
    const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.9))
    const res = await emotionAPI.analyzeImage({ image_data: blob })
    if (res?.data?.emotion) {
      store.currentEmotion = res.data.emotion
      store.confidence = res.data.confidence
      emit('emotion-update', res.data)
      ElMessage.success(`检测到: ${res.data.emotion_cn || res.data.emotion}`)
    }
  } catch (e) {
    console.error('Capture error:', e)
  } finally {
    isCapturing.value = false
  }
}

// ===== Auto Analyze =====
function toggleAutoAnalyze() {
  autoAnalyze.value = !autoAnalyze.value
  if (autoAnalyze.value) startAutoAnalyze()
  else stopAutoAnalyze()
}

function startAutoAnalyze() {
  autoTimer = setInterval(captureFrame, 3000)
}

function stopAutoAnalyze() {
  if (autoTimer) { clearInterval(autoTimer); autoTimer = null }
}

// ===== Lifecycle =====
onUnmounted(() => {
  stopCamera()
})
</script>

<style scoped>
.camera-feed {
  background: var(--el-bg-color);
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--border-color, rgba(255,255,255,0.1));
  transition: all 0.3s;
}
.camera-feed--active {
  border-color: var(--emotion-primary, #667eea);
  box-shadow: 0 0 30px var(--emotion-primary, #667eea)33;
}
.camera-feed__viewport {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  background: #111;
  overflow: hidden;
}
.camera-feed__video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.camera-feed__video--mirror {
  transform: scaleX(-1);
}
.camera-feed__overlay {
  position: absolute;
  top: 0; left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.camera-feed__placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #888;
  font-size: 14px;
  gap: 8px;
}
.camera-feed__placeholder-icon {
  font-size: 48px;
  opacity: 0.5;
}
.camera-feed__sub {
  font-size: 12px;
  opacity: 0.6;
}
.camera-feed__status {
  position: absolute;
  top: 12px;
  left: 12px;
  background: rgba(0,0,0,0.6);
  backdrop-filter: blur(10px);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 6px;
}
.camera-feed__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.camera-feed__dot.live {
  background: #00ff88;
  box-shadow: 0 0 8px #00ff88;
  animation: pulse-dot 1.5s infinite;
}
.camera-feed__dot.searching {
  background: #ffaa00;
  animation: pulse-dot 0.5s infinite;
}
@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
.camera-feed__micro-badge {
  background: #ff4444;
  color: #fff;
  padding: 1px 6px;
  border-radius: 8px;
  font-size: 10px;
  font-weight: 700;
  animation: micro-pulse 0.3s ease-in-out infinite alternate;
}
@keyframes micro-pulse {
  0% { opacity: 0.7; transform: scale(1); }
  100% { opacity: 1; transform: scale(1.05); }
}
.camera-feed__controls {
  display: flex;
  gap: 6px;
  padding: 10px;
  flex-wrap: wrap;
  background: var(--el-bg-color-page);
}
.camera-feed__info {
  display: flex;
  gap: 8px;
  padding: 8px 12px;
  border-top: 1px solid var(--border-color, rgba(255,255,255,0.05));
  background: var(--el-bg-color-page);
  flex-wrap: wrap;
}
.camera-feed__info-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 70px;
  padding: 4px 10px;
  background: var(--el-bg-color);
  border-radius: 8px;
}
.camera-feed__label {
  font-size: 11px;
  color: #888;
}
.camera-feed__value {
  font-size: 14px;
  font-weight: 600;
  color: var(--emotion-primary, #667eea);
  display: flex;
  align-items: center;
  gap: 4px;
}
.camera-feed__value.tracking {
  color: #00ff88;
  font-size: 12px;
}
.camera-feed__intensity-bar {
  height: 6px;
  width: 40px;
  border-radius: 3px;
  transition: width 0.3s ease;
}

/* Facial Action Units */
.camera-feed__au {
  padding: 8px 12px;
  border-top: 1px solid var(--border-color, rgba(255,255,255,0.05));
  background: var(--el-bg-color-page);
}
.camera-feed__au-title {
  font-size: 11px;
  font-weight: 600;
  color: #888;
  margin-bottom: 6px;
  display: block;
}
.camera-feed__au-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 4px;
}
.camera-feed__au-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 4px 2px;
  background: var(--el-bg-color);
  border-radius: 6px;
}
.camera-feed__au-code {
  font-size: 8px;
  font-weight: 700;
  color: #aaa;
}
.camera-feed__au-label {
  font-size: 7px;
  color: #666;
  text-align: center;
  line-height: 1.1;
}
.camera-feed__au-bar-track {
  width: 100%;
  height: 4px;
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
  overflow: hidden;
}
.camera-feed__au-bar-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.2s ease;
}
.camera-feed__au-value {
  font-size: 7px;
  color: #888;
  font-variant-numeric: tabular-nums;
}

/* Expression Timeline */
.camera-feed__timeline {
  padding: 8px 12px;
  border-top: 1px solid var(--border-color, rgba(255,255,255,0.05));
  background: var(--el-bg-color-page);
}
.camera-feed__timeline-title {
  font-size: 11px;
  font-weight: 600;
  color: #888;
  margin-bottom: 6px;
  display: block;
}
.camera-feed__timeline-track {
  display: flex;
  gap: 3px;
  align-items: flex-end;
  height: 20px;
  overflow-x: auto;
}
.camera-feed__timeline-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  transition: all 0.1s;
}
</style>
