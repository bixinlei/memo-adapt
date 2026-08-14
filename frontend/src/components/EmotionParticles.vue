<template>
  <div class="emotion-particles" ref="containerRef">
    <canvas ref="canvasRef" class="emotion-particles__canvas" />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useEmotionStore } from '@/stores/emotion'

const props = defineProps({
  emotion: {
    type: String,
    default: null
  },
  density: {
    type: Number,
    default: 50,
    validator: (v) => v >= 20 && v <= 100
  }
})

const emit = defineEmits(['particle-count'])

const containerRef = ref(null)
const canvasRef = ref(null)

const emotionStore = useEmotionStore()

// ===== Particle System State =====
let particles = []
let animationFrameId = null
let mouseX = -1000
let mouseY = -1000
let canvasWidth = 0
let canvasHeight = 0
let isVisible = true
let resizeObserver = null
let visibilityTimer = null

// ===== Emotion Color Map =====
const emotionColors = {
  happy: { primary: '#f6d365', secondary: '#fda085', glow: 'rgba(246, 211, 101, 0.3)' },
  sad: { primary: '#a8c0ff', secondary: '#3f2b96', glow: 'rgba(168, 192, 255, 0.3)' },
  angry: { primary: '#ff6b6b', secondary: '#c0392b', glow: 'rgba(255, 107, 107, 0.3)' },
  fear: { primary: '#a18cd1', secondary: '#302b63', glow: 'rgba(161, 140, 209, 0.3)' },
  surprise: { primary: '#f093fb', secondary: '#f5576c', glow: 'rgba(240, 147, 251, 0.3)' },
  disgust: { primary: '#4facfe', secondary: '#00f2fe', glow: 'rgba(79, 172, 254, 0.3)' },
  neutral: { primary: '#667eea', secondary: '#764ba2', glow: 'rgba(102, 126, 234, 0.3)' },
  anxious: { primary: '#f5af19', secondary: '#f12711', glow: 'rgba(245, 175, 25, 0.3)' },
  calm: { primary: '#11998e', secondary: '#38ef7d', glow: 'rgba(17, 153, 142, 0.3)' }
}

const currentColors = computed(() => {
  const emo = props.emotion || emotionStore.currentEmotion || 'neutral'
  return emotionColors[emo] || emotionColors.neutral
})

// ===== Particle Class =====
class Particle {
  constructor(w, h) {
    this.reset(w, h, true)
  }

  reset(w, h, initial = false) {
    this.x = Math.random() * w
    this.y = initial ? Math.random() * h : -20
    this.size = randomBetween(2, 6)
    this.speedX = randomBetween(-0.4, 0.4)
    this.speedY = randomBetween(0.3, 0.8)
    this.opacity = randomBetween(0.2, 0.7)
    this.pulseSpeed = randomBetween(0.01, 0.03)
    this.pulseOffset = Math.random() * Math.PI * 2
    this.rotation = Math.random() * Math.PI * 2
    this.rotationSpeed = randomBetween(-0.02, 0.02)
    this.shape = this.getRandomShape()
    this.sizeVariation = randomBetween(0.8, 1.2)
    this.trail = []
    this.maxTrail = 3
  }

  getRandomShape() {
    const emo = props.emotion || emotionStore.currentEmotion || 'neutral'
    switch (emo) {
      case 'happy': return ['circle', 'star', 'circle', 'star'][Math.floor(Math.random() * 4)]
      case 'surprise': return ['star', 'star', 'circle', 'diamond'][Math.floor(Math.random() * 4)]
      case 'sad': return ['circle', 'circle', 'teardrop'][Math.floor(Math.random() * 3)]
      case 'angry': return ['diamond', 'diamond', 'star'][Math.floor(Math.random() * 3)]
      case 'fear': return ['circle', 'triangle', 'circle'][Math.floor(Math.random() * 3)]
      case 'calm': return ['circle', 'circle', 'heart'][Math.floor(Math.random() * 3)]
      case 'anxious': return ['triangle', 'diamond'][Math.floor(Math.random() * 2)]
      default: return ['circle', 'circle', 'star', 'heart'][Math.floor(Math.random() * 4)]
    }
  }

  update(w, h, mouseX, mouseY) {
    // Store trail
    if (this.trail.length >= this.maxTrail) {
      this.trail.shift()
    }
    this.trail.push({ x: this.x, y: this.y, opacity: this.opacity * 0.3 })

    // Base movement
    this.x += this.speedX
    this.y += this.speedY

    // Gentle floating sine wave
    this.x += Math.sin(this.y * 0.01 + Date.now() * 0.001) * 0.15
    this.y += Math.cos(this.x * 0.01 + Date.now() * 0.001) * 0.1

    // Rotation
    this.rotation += this.rotationSpeed

    // Mouse interaction - gentle attraction/repulsion
    const dx = this.x - mouseX
    const dy = this.y - mouseY
    const dist = Math.sqrt(dx * dx + dy * dy)

    if (dist < 150 && dist > 0) {
      const force = (150 - dist) / 150 * 0.5
      const angle = Math.atan2(dy, dx)
      // Gentle push away from cursor
      this.x += Math.cos(angle) * force
      this.y += Math.sin(angle) * force
      // Slightly increase opacity near cursor
      this.opacity = Math.min(0.9, this.opacity + 0.02)
    }

    // Pulsing opacity
    this.opacity = Math.max(0.1, Math.min(0.8,
      this.opacity + Math.sin(Date.now() * this.pulseSpeed + this.pulseOffset) * 0.005
    ))

    // Wrap around edges
    if (this.x > w + 20) this.x = -20
    if (this.x < -20) this.x = w + 20
    if (this.y > h + 20) {
      this.y = -20
      this.x = Math.random() * w
    }
    if (this.y < -20) this.y = h + 20
  }

  draw(ctx, colors) {
    const size = this.size * this.sizeVariation

    ctx.save()
    ctx.translate(this.x, this.y)
    ctx.rotate(this.rotation)
    ctx.globalAlpha = this.opacity

    // Glow effect
    ctx.shadowColor = colors.primary
    ctx.shadowBlur = size * 3

    // Gradient fill
    const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, size)
    gradient.addColorStop(0, colors.primary)
    gradient.addColorStop(0.6, colors.secondary)
    gradient.addColorStop(1, 'transparent')
    ctx.fillStyle = gradient

    // Draw based on shape
    switch (this.shape) {
      case 'circle':
        this.drawCircle(ctx, size)
        break
      case 'star':
        this.drawStar(ctx, size)
        break
      case 'heart':
        this.drawHeart(ctx, size)
        break
      case 'diamond':
        this.drawDiamond(ctx, size)
        break
      case 'triangle':
        this.drawTriangle(ctx, size)
        break
      case 'teardrop':
        this.drawTeardrop(ctx, size)
        break
      default:
        this.drawCircle(ctx, size)
    }

    ctx.restore()
  }

  drawCircle(ctx, size) {
    ctx.beginPath()
    ctx.arc(0, 0, size, 0, Math.PI * 2)
    ctx.fill()
  }

  drawStar(ctx, size) {
    ctx.beginPath()
    const spikes = 5
    const outerRadius = size
    const innerRadius = size * 0.4
    for (let i = 0; i < spikes * 2; i++) {
      const radius = i % 2 === 0 ? outerRadius : innerRadius
      const angle = (i * Math.PI) / spikes - Math.PI / 2
      const x = Math.cos(angle) * radius
      const y = Math.sin(angle) * radius
      if (i === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    }
    ctx.closePath()
    ctx.fill()
  }

  drawHeart(ctx, size) {
    const s = size * 0.8
    ctx.beginPath()
    ctx.moveTo(0, s * 0.3)
    ctx.bezierCurveTo(-s * 0.8, -s * 0.3, -s * 0.8, -s * 0.8, 0, -s * 0.5)
    ctx.bezierCurveTo(s * 0.8, -s * 0.8, s * 0.8, -s * 0.3, 0, s * 0.3)
    ctx.fill()
  }

  drawDiamond(ctx, size) {
    ctx.beginPath()
    ctx.moveTo(0, -size)
    ctx.lineTo(size, 0)
    ctx.lineTo(0, size)
    ctx.lineTo(-size, 0)
    ctx.closePath()
    ctx.fill()
  }

  drawTriangle(ctx, size) {
    ctx.beginPath()
    ctx.moveTo(0, -size)
    ctx.lineTo(size * 0.866, size * 0.5)
    ctx.lineTo(-size * 0.866, size * 0.5)
    ctx.closePath()
    ctx.fill()
  }

  drawTeardrop(ctx, size) {
    ctx.beginPath()
    ctx.arc(0, -size * 0.3, size * 0.5, 0, Math.PI * 2)
    ctx.moveTo(-size * 0.5, -size * 0.3)
    ctx.quadraticCurveTo(size * 0.5, -size * 0.3, 0, size * 0.8)
    ctx.quadraticCurveTo(-size * 0.5, -size * 0.3, -size * 0.5, -size * 0.3)
    ctx.fill()
  }
}

// ===== Utility =====
function randomBetween(min, max) {
  return Math.random() * (max - min) + min
}

// ===== System Init =====
function initParticleSystem() {
  const canvas = canvasRef.value
  const container = containerRef.value
  if (!canvas || !container) return

  canvasWidth = container.clientWidth
  canvasHeight = container.clientHeight

  canvas.width = canvasWidth * devicePixelRatio
  canvas.height = canvasHeight * devicePixelRatio
  canvas.style.width = canvasWidth + 'px'
  canvas.style.height = canvasHeight + 'px'

  const ctx = canvas.getContext('2d')
  ctx.scale(devicePixelRatio, devicePixelRatio)

  // Calculate particle count based on density and area
  const area = canvasWidth * canvasHeight
  const baseCount = Math.floor(area / 15000)
  const particleCount = Math.max(10, Math.min(80, Math.floor(baseCount * (props.density / 50))))

  // Create particles
  particles = []
  for (let i = 0; i < particleCount; i++) {
    particles.push(new Particle(canvasWidth, canvasHeight))
  }

  emit('particle-count', particleCount)

  // Start animation
  startAnimation(ctx)
}

function startAnimation(ctx) {
  const colors = currentColors.value

  function animate() {
    // Clear with trail effect
    ctx.fillStyle = 'rgba(0, 0, 0, 0.05)'
    ctx.fillRect(0, 0, canvasWidth, canvasHeight)

    // Update and draw each particle
    for (const particle of particles) {
      particle.update(canvasWidth, canvasHeight, mouseX, mouseY)
      particle.draw(ctx, colors)

      // Draw connection lines between nearby particles
      drawConnections(ctx, particle, colors)
    }

    animationFrameId = requestAnimationFrame(animate)
  }

  animate()
}

function drawConnections(ctx, particle, colors) {
  const maxDist = 80
  for (const other of particles) {
    if (particle === other) continue

    const dx = particle.x - other.x
    const dy = particle.y - other.y
    const dist = Math.sqrt(dx * dx + dy * dy)

    if (dist < maxDist) {
      const opacity = (1 - dist / maxDist) * 0.15 * particle.opacity
      ctx.beginPath()
      ctx.moveTo(particle.x, particle.y)
      ctx.lineTo(other.x, other.y)
      ctx.strokeStyle = colors.primary
      ctx.globalAlpha = opacity
      ctx.lineWidth = 0.5
      ctx.stroke()
      ctx.globalAlpha = 1
    }
  }
}

// ===== Resize Handling =====
function setupResizeObserver() {
  if (!containerRef.value) return

  resizeObserver = new ResizeObserver((entries) => {
    for (const entry of entries) {
      const { width, height } = entry.contentRect
      if (width > 0 && height > 0) {
        canvasWidth = width
        canvasHeight = height
        const canvas = canvasRef.value
        if (canvas) {
          canvas.width = canvasWidth * devicePixelRatio
          canvas.height = canvasHeight * devicePixelRatio
          canvas.style.width = canvasWidth + 'px'
          canvas.style.height = canvasHeight + 'px'
        }

        // Reposition particles to fit new size
        for (const p of particles) {
          p.x = Math.min(p.x, canvasWidth)
          p.y = Math.min(p.y, canvasHeight)
        }
      }
    }
  })

  resizeObserver.observe(containerRef.value)
}

// ===== Mouse Tracking =====
function setupMouseTracking() {
  const container = containerRef.value
  if (!container) return

  container.addEventListener('mousemove', (e) => {
    const rect = container.getBoundingClientRect()
    mouseX = e.clientX - rect.left
    mouseY = e.clientY - rect.top
  })

  container.addEventListener('mouseleave', () => {
    mouseX = -1000
    mouseY = -1000
  })
}

// ===== Visibility Handling (low CPU) =====
function setupVisibilityTracking() {
  document.addEventListener('visibilitychange', () => {
    isVisible = !document.hidden

    if (isVisible) {
      // Resume animation
      if (!animationFrameId && canvasRef.value) {
        const ctx = canvasRef.value.getContext('2d')
        ctx.scale(devicePixelRatio, devicePixelRatio)
        startAnimation(ctx)
      }
    } else {
      // Pause animation to save CPU
      if (animationFrameId) {
        cancelAnimationFrame(animationFrameId)
        animationFrameId = null
      }
    }
  })
}

// ===== Watchers =====
watch(() => props.density, () => {
  // Rebuild particle system
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  initParticleSystem()
})

watch(currentColors, () => {
  // Colors update reactively through the animate loop
})

watch(() => props.emotion, () => {
  // Update shapes for existing particles
  for (const p of particles) {
    p.shape = p.getRandomShape()
  }
})

// ===== Lifecycle =====
onMounted(() => {
  nextTick(() => {
    initParticleSystem()
    setupResizeObserver()
    setupMouseTracking()
    setupVisibilityTracking()
  })
})

onUnmounted(() => {
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
    animationFrameId = null
  }
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  particles = []
})
</script>

<style lang="scss" scoped>
.emotion-particles {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  pointer-events: auto;
  z-index: 0;

  &__canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    display: block;
  }
}
</style>
