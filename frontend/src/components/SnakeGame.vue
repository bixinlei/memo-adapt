<template>
  <div class="snake-game" @keydown="handleKey" tabindex="0" ref="gameRef">
    <div class="snake-game__header">
      <div>
        <h2>🐍 贪吃蛇</h2>
        <p>方向键控制，吃到食物变长！</p>
      </div>
      <div class="snake-game__scores">
        <div class="snake-game__score-box">
          <span>分数</span>
          <strong>{{ score }}</strong>
        </div>
        <div class="snake-game__score-box">
          <span>最高</span>
          <strong>{{ bestScore }}</strong>
        </div>
      </div>
    </div>
    <div class="snake-game__board-wrapper">
      <canvas ref="canvasRef" class="snake-game__canvas" :width="canvasSize" :height="canvasSize"></canvas>
      <div v-if="gameState === 'ready'" class="snake-game__overlay">
        <button class="snake-game__btn" @click="startGame">开始游戏</button>
      </div>
      <div v-if="gameState === 'over'" class="snake-game__overlay">
        <div class="snake-game__overlay-text">游戏结束！得分：{{ score }}</div>
        <button class="snake-game__btn" @click="startGame">再来一局</button>
      </div>
      <div v-if="gameState === 'paused'" class="snake-game__overlay">
        <div class="snake-game__overlay-text">⏸ 已暂停</div>
        <button class="snake-game__btn" @click="resumeGame">继续</button>
      </div>
    </div>
    <div class="snake-game__controls">
      <button class="snake-game__ctrl-btn" @click="togglePause">{{ gameState === 'paused' ? '▶ 继续' : '⏸ 暂停' }}</button>
      <button class="snake-game__ctrl-btn" @click="startGame">🔄 重来</button>
      <div class="snake-game__dpad">
        <button class="snake-game__dir" @click="setDir('up')">⬆</button>
        <div>
          <button class="snake-game__dir" @click="setDir('left')">⬅</button>
          <button class="snake-game__dir" @click="setDir('down')">⬇</button>
          <button class="snake-game__dir" @click="setDir('right')">➡</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'

const CELL_SIZE = 20
const COLS = 20
const ROWS = 20
const canvasSize = COLS * CELL_SIZE

const gameRef = ref(null)
const canvasRef = ref(null)
const score = ref(0)
const bestScore = ref(parseInt(localStorage.getItem('snake_best') || '0'))
const gameState = ref('ready')

let snake = []
let food = {}
let direction = 'right'
let nextDirection = 'right'
let gameLoop = null
let speed = 150

function startGame() {
  snake = [
    { x: 5, y: 10 },
    { x: 4, y: 10 },
    { x: 3, y: 10 },
  ]
  direction = 'right'
  nextDirection = 'right'
  score.value = 0
  speed = 150
  gameState.value = 'playing'
  spawnFood()
  draw()
  clearInterval(gameLoop)
  gameLoop = setInterval(update, speed)
  gameRef.value?.focus()
}

function resumeGame() {
  gameState.value = 'playing'
  gameLoop = setInterval(update, speed)
  gameRef.value?.focus()
}

function togglePause() {
  if (gameState.value === 'playing') {
    gameState.value = 'paused'
    clearInterval(gameLoop)
    gameLoop = null
  } else if (gameState.value === 'paused') {
    resumeGame()
  }
}

function spawnFood() {
  const maxAttempts = 1000
  for (let i = 0; i < maxAttempts; i++) {
    const fx = Math.floor(Math.random() * COLS)
    const fy = Math.floor(Math.random() * ROWS)
    if (!snake.some(s => s.x === fx && s.y === fy)) {
      food = { x: fx, y: fy }
      return
    }
  }
}

function update() {
  direction = nextDirection

  const head = { ...snake[0] }
  switch (direction) {
    case 'up': head.y--; break
    case 'down': head.y++; break
    case 'left': head.x--; break
    case 'right': head.x++; break
  }

  // Wall wrap
  if (head.x < 0) head.x = COLS - 1
  if (head.x >= COLS) head.x = 0
  if (head.y < 0) head.y = ROWS - 1
  if (head.y >= ROWS) head.y = 0

  // Self collision
  if (snake.some(s => s.x === head.x && s.y === head.y)) {
    gameState.value = 'over'
    clearInterval(gameLoop)
    gameLoop = null
    if (score.value > bestScore.value) {
      bestScore.value = score.value
      localStorage.setItem('snake_best', bestScore.value.toString())
    }
    draw()
    return
  }

  snake.unshift(head)

  if (head.x === food.x && head.y === food.y) {
    score.value += 10
    spawnFood()
    // Speed up slightly
    if (speed > 60) {
      speed -= 2
      clearInterval(gameLoop)
      gameLoop = setInterval(update, speed)
    }
  } else {
    snake.pop()
  }

  draw()
}

function draw() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')

  // Background
  ctx.fillStyle = '#1a1a2e'
  ctx.fillRect(0, 0, canvasSize, canvasSize)

  // Grid
  ctx.strokeStyle = '#16213e'
  ctx.lineWidth = 1
  for (let i = 0; i <= COLS; i++) {
    ctx.beginPath()
    ctx.moveTo(i * CELL_SIZE, 0)
    ctx.lineTo(i * CELL_SIZE, canvasSize)
    ctx.stroke()
    ctx.beginPath()
    ctx.moveTo(0, i * CELL_SIZE)
    ctx.lineTo(canvasSize, i * CELL_SIZE)
    ctx.stroke()
  }

  // Food
  ctx.fillStyle = '#e94560'
  ctx.shadowColor = '#e94560'
  ctx.shadowBlur = 10
  ctx.beginPath()
  ctx.arc(food.x * CELL_SIZE + CELL_SIZE / 2, food.y * CELL_SIZE + CELL_SIZE / 2, CELL_SIZE / 2 - 2, 0, Math.PI * 2)
  ctx.fill()
  ctx.shadowBlur = 0

  // Snake body
  snake.forEach((seg, i) => {
    const ratio = i / snake.length
    const r = Math.round(46 + ratio * 30)
    const g = Math.round(134 - ratio * 40)
    const b = Math.round(171 - ratio * 30)
    ctx.fillStyle = `rgb(${r},${g},${b})`
    ctx.shadowColor = `rgba(${r},${g},${b},0.5)`
    ctx.shadowBlur = i === 0 ? 12 : 4
    const padding = i === 0 ? 1 : 2
    ctx.beginPath()
    ctx.roundRect(seg.x * CELL_SIZE + padding, seg.y * CELL_SIZE + padding, CELL_SIZE - padding * 2, CELL_SIZE - padding * 2, 4)
    ctx.fill()
  })
  ctx.shadowBlur = 0

  // Eyes on head
  if (snake.length > 0) {
    const head = snake[0]
    ctx.fillStyle = '#fff'
    const cx = head.x * CELL_SIZE + CELL_SIZE / 2
    const cy = head.y * CELL_SIZE + CELL_SIZE / 2
    const off = 4
    if (direction === 'right') {
      ctx.beginPath(); ctx.arc(cx + off, cy - off, 3, 0, Math.PI * 2); ctx.fill()
      ctx.beginPath(); ctx.arc(cx + off, cy + off, 3, 0, Math.PI * 2); ctx.fill()
    } else if (direction === 'left') {
      ctx.beginPath(); ctx.arc(cx - off, cy - off, 3, 0, Math.PI * 2); ctx.fill()
      ctx.beginPath(); ctx.arc(cx - off, cy + off, 3, 0, Math.PI * 2); ctx.fill()
    } else if (direction === 'up') {
      ctx.beginPath(); ctx.arc(cx - off, cy - off, 3, 0, Math.PI * 2); ctx.fill()
      ctx.beginPath(); ctx.arc(cx + off, cy - off, 3, 0, Math.PI * 2); ctx.fill()
    } else {
      ctx.beginPath(); ctx.arc(cx - off, cy + off, 3, 0, Math.PI * 2); ctx.fill()
      ctx.beginPath(); ctx.arc(cx + off, cy + off, 3, 0, Math.PI * 2); ctx.fill()
    }
    ctx.fillStyle = '#111'
    ctx.beginPath(); ctx.arc(cx + off, cy - off, 1.5, 0, Math.PI * 2); ctx.fill()
    ctx.beginPath(); ctx.arc(cx + off, cy + off, 1.5, 0, Math.PI * 2); ctx.fill()
  }
}

function handleKey(e) {
  const map = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }
  const dir = map[e.key]
  if (dir) {
    e.preventDefault()
    setDir(dir)
  }
  if (e.key === ' ' || e.key === 'Escape') {
    e.preventDefault()
    togglePause()
  }
}

function setDir(dir) {
  const opposites = { up: 'down', down: 'up', left: 'right', right: 'left' }
  if (dir !== opposites[direction]) {
    nextDirection = dir
  }
  if (gameState.value === 'ready') startGame()
}

onMounted(() => {
  draw()
  gameRef.value?.focus()
})

onUnmounted(() => {
  if (gameLoop) clearInterval(gameLoop)
})
</script>

<style scoped>
.snake-game {
  max-width: 440px;
  margin: 0 auto;
  outline: none;
}
.snake-game__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.snake-game__header h2 { margin: 0; font-size: 1.4rem; }
.snake-game__header p { margin: 2px 0 0; font-size: 0.78rem; color: #888; }
.snake-game__scores { display: flex; gap: 8px; }
.snake-game__score-box {
  background: #16213e;
  border-radius: 6px;
  padding: 5px 12px;
  text-align: center;
}
.snake-game__score-box span { display: block; font-size: 0.7rem; color: #aaa; }
.snake-game__score-box strong { font-size: 1.1rem; color: #e94560; }
.snake-game__board-wrapper {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background: #1a1a2e;
}
.snake-game__canvas {
  display: block;
  width: 100%;
  aspect-ratio: 1;
}
.snake-game__overlay {
  position: absolute;
  inset: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
}
.snake-game__overlay-text {
  font-size: 1.5rem;
  color: #fff;
  font-weight: bold;
}
.snake-game__btn {
  padding: 10px 28px;
  border: none;
  border-radius: 8px;
  background: linear-gradient(135deg, #e94560, #c23152);
  color: #fff;
  font-size: 1rem;
  cursor: pointer;
  transition: transform 0.15s;
}
.snake-game__btn:hover { transform: scale(1.05); }
.snake-game__controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  gap: 8px;
  flex-wrap: wrap;
}
.snake-game__ctrl-btn {
  padding: 6px 14px;
  border: none;
  border-radius: 6px;
  background: var(--emotion-primary, #667eea);
  color: #fff;
  cursor: pointer;
  font-size: 0.85rem;
}
.snake-game__dpad {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.snake-game__dpad > div { display: flex; gap: 2px; }
.snake-game__dir {
  width: 36px; height: 36px;
  border: none; border-radius: 6px;
  background: #16213e;
  color: #e94560;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.15s;
}
.snake-game__dir:hover { background: #1a1a3e; }
.snake-game__dir:active { transform: scale(0.95); }
</style>
