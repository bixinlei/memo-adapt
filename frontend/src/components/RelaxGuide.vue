<template>
  <div class="breathing-guide" :class="{ active: isActive }">
    <div class="breathing-guide__header">
      <el-icon :size="18"><WindPower /></el-icon>
      <span>呼吸引导</span>
      <el-tag size="small" :type="isActive ? 'success' : 'info'" effect="plain">
        {{ isActive ? '进行中' : '已暂停' }}
      </el-tag>
    </div>

    <div class="breathing-guide__visual" @click="toggleBreathing">
      <!-- Outer glow rings -->
      <div class="breathing-guide__rings">
        <div class="breathing-guide__ring breathing-guide__ring--1"></div>
        <div class="breathing-guide__ring breathing-guide__ring--2"></div>
        <div class="breathing-guide__ring breathing-guide__ring--3"></div>
      </div>

      <!-- Main circle -->
      <div class="breathing-guide__circle" :class="phase">
        <div class="breathing-guide__circle-inner">
          <span class="breathing-guide__emoji">{{ currentEmoji }}</span>
        </div>
      </div>

      <!-- Phase label -->
      <div class="breathing-guide__phase">
        <span>{{ phaseLabel }}</span>
        <span class="breathing-guide__countdown">{{ countdown }}s</span>
      </div>
    </div>

    <!-- Pattern selector -->
    <div class="breathing-guide__patterns">
      <button
        v-for="p in patterns"
        :key="p.id"
        class="breathing-guide__pattern-btn"
        :class="{ active: currentPattern === p.id }"
        @click="selectPattern(p.id)"
        :title="p.label"
      >
        <span class="breathing-guide__pattern-name">{{ p.label }}</span>
        <span class="breathing-guide__pattern-ratio">{{ p.ratio }}</span>
      </button>
    </div>

    <!-- Controls -->
    <div class="breathing-guide__controls">
      <el-button
        :type="isActive ? 'danger' : 'primary'"
        :icon="isActive ? 'VideoPause' : 'VideoPlay'"
        circle
        @click="toggleBreathing"
      />
      <el-button
        text
        :icon="'Refresh'"
        circle
        @click="resetBreathing"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { useEmotionStore } from '@/stores/emotion'

const emotionStore = useEmotionStore()

const isActive = ref(false)
const phase = ref('inhale')
const countdown = ref(4)
const currentPattern = ref('box')
let timer = null
let cycleTimer = null

// Breathing pattern presets
const patterns = [
  { id: 'box', label: '盒式', ratio: '4-4-4-4', inhale: 4, hold: 4, exhale: 4, rest: 4 },
  { id: '478', label: '4-7-8', ratio: '4-7-8-0', inhale: 4, hold: 7, exhale: 8, rest: 0 },
  { id: '444', label: '4-4-4', ratio: '4-4-4-0', inhale: 4, hold: 4, exhale: 4, rest: 0 },
  { id: 'relax', label: '放松', ratio: '4-2-6-2', inhale: 4, hold: 2, exhale: 6, rest: 2 }
]

const currentPatternData = computed(() => {
  return patterns.find(p => p.id === currentPattern.value) || patterns[0]
})

const currentEmoji = computed(() => {
  switch (phase.value) {
    case 'inhale': return '🌬️'
    case 'hold': return '💎'
    case 'exhale': return '🌊'
    case 'rest': return '✨'
    default: return '😌'
  }
})

const phaseLabel = computed(() => {
  switch (phase.value) {
    case 'inhale': return '吸气'
    case 'hold': return '屏息'
    case 'exhale': return '呼气'
    case 'rest': return '休息'
    default: return ''
  }
})

function startBreathing() {
  const pattern = currentPatternData.value
  const phases = [
    { name: 'inhale', duration: pattern.inhale },
    { name: 'hold', duration: pattern.hold },
    { name: 'exhale', duration: pattern.exhale },
    { name: 'rest', duration: pattern.rest }
  ].filter(p => p.duration > 0)

  let phaseIndex = 0
  phase.value = phases[0].name
  countdown.value = phases[0].duration

  function runPhase() {
    if (!isActive.value) return

    const current = phases[phaseIndex]
    phase.value = current.name
    countdown.value = current.duration

    clearInterval(timer)
    timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) {
        clearInterval(timer)
        phaseIndex = (phaseIndex + 1) % phases.length
        runPhase()
      }
    }, 1000)
  }

  runPhase()
}

function stopBreathing() {
  clearInterval(timer)
  clearInterval(cycleTimer)
  phase.value = 'inhale'
  countdown.value = currentPatternData.value.inhale
}

function toggleBreathing() {
  isActive.value = !isActive.value
  if (isActive.value) {
    startBreathing()
  } else {
    stopBreathing()
  }
}

function resetBreathing() {
  stopBreathing()
  isActive.value = false
  phase.value = 'inhale'
  countdown.value = currentPatternData.value.inhale
}

function selectPattern(id) {
  currentPattern.value = id
  if (isActive.value) {
    stopBreathing()
    startBreathing()
  } else {
    const pattern = patterns.find(p => p.id === id) || patterns[0]
    phase.value = 'inhale'
    countdown.value = pattern.inhale
  }
}

onUnmounted(() => {
  stopBreathing()
})
</script>

<style lang="scss" scoped>
.breathing-guide {
  background: var(--bg-card);
  border-radius: var(--border-radius-md);
  border: 1px solid var(--border-color);
  padding: 20px;
  backdrop-filter: blur(10px);
  transition: all var(--transition-normal);

  &:hover {
    border-color: var(--emotion-primary);
    box-shadow: var(--shadow-md);
  }

  &__header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 16px;
  }

  &__visual {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 200px;
    cursor: pointer;
    user-select: none;
  }

  &__rings {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__ring {
    position: absolute;
    border-radius: 50%;
    border: 1px solid var(--emotion-primary);
    opacity: 0;

    &.active & {
      animation: ring-expand 4s ease-out infinite;
    }

    &--1 {
      width: 140px;
      height: 140px;
      animation-delay: 0s;
    }
    &--2 {
      width: 180px;
      height: 180px;
      animation-delay: 0.5s;
    }
    &--3 {
      width: 220px;
      height: 220px;
      animation-delay: 1s;
    }
  }

  &__circle {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    background: var(--emotion-gradient);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all var(--transition-slow);
    box-shadow: 0 0 30px var(--emotion-shadow);
    position: relative;
    z-index: 2;

    &.inhale {
      transform: scale(1.3);
      box-shadow: 0 0 50px var(--emotion-shadow);
    }
    &.hold {
      transform: scale(1.3);
    }
    &.exhale {
      transform: scale(0.8);
      box-shadow: 0 0 20px var(--emotion-shadow);
    }
    &.rest {
      transform: scale(0.8);
    }
  }

  &__circle-inner {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__emoji {
    font-size: 2rem;
    transition: transform var(--transition-normal);
  }

  &__phase {
    margin-top: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
    position: relative;
    z-index: 2;
  }

  &__countdown {
    color: var(--emotion-primary);
    font-size: 1.1rem;
    font-variant-numeric: tabular-nums;
  }

  &__patterns {
    display: flex;
    gap: 8px;
    margin-top: 16px;
    flex-wrap: wrap;
  }

  &__pattern-btn {
    flex: 1;
    min-width: 60px;
    padding: 8px 12px;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius-sm);
    background: transparent;
    cursor: pointer;
    text-align: center;
    transition: all var(--transition-fast);

    &:hover {
      border-color: var(--emotion-primary);
      background: var(--emotion-light);
    }

    &.active {
      border-color: var(--emotion-primary);
      background: var(--emotion-light);
      color: var(--emotion-primary);
    }
  }

  &__pattern-name {
    display: block;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-primary);
  }

  &__pattern-ratio {
    display: block;
    font-size: 0.7rem;
    color: var(--text-muted);
    margin-top: 2px;
  }

  &__controls {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-top: 16px;
  }
}

@keyframes ring-expand {
  0% {
    opacity: 0.4;
    transform: scale(0.6);
  }
  100% {
    opacity: 0;
    transform: scale(1.2);
  }
}
</style>
