<template>
  <div class="mine-game">
    <div class="mine-game__header">
      <div>
        <h2>💣 扫雷</h2>
        <p>点击翻开格子，别踩雷！</p>
      </div>
      <div class="mine-game__info">
        <span class="mine-game__mines">💣 {{ mineCount - flagCount }}</span>
        <button class="mine-game__restart" @click="initGame">{{ gameState === 'over' ? '😵' : gameState === 'won' ? '😎' : '🙂' }}</button>
        <span class="mine-game__time">⏱ {{ time }}</span>
      </div>
    </div>
    <div class="mine-game__board" :style="{ gridTemplateColumns: `repeat(${COLS}, 1fr)` }">
      <button v-for="(cell, i) in cells" :key="i"
        class="mine-game__cell"
        :class="{
          'mine-game__cell--revealed': cell.revealed,
          'mine-game__cell--mine': cell.revealed && cell.mine,
          'mine-game__cell--flagged': cell.flagged && !cell.revealed,
          [`mine-game__cell--n${cell.adjacent}`]: cell.revealed && !cell.mine && cell.adjacent > 0,
        }"
        @click="reveal(i)"
        @contextmenu.prevent="flag(i)"
      >
        <span v-if="cell.revealed && cell.mine">💣</span>
        <span v-else-if="cell.revealed && cell.adjacent > 0">{{ cell.adjacent }}</span>
        <span v-else-if="cell.flagged">🚩</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const ROWS = 9
const COLS = 9
const MINES = 10

const cells = ref([])
const gameState = ref('ready')
const flagCount = ref(0)
const mineCount = ref(MINES)
const time = ref(0)
let timer = null

function initGame() {
  const newCells = []
  for (let i = 0; i < ROWS * COLS; i++) {
    newCells.push({ mine: false, revealed: false, flagged: false, adjacent: 0 })
  }
  // Place mines
  let placed = 0
  while (placed < MINES) {
    const idx = Math.floor(Math.random() * newCells.length)
    if (!newCells[idx].mine) {
      newCells[idx].mine = true
      placed++
    }
  }
  // Calculate adjacent
  for (let i = 0; i < ROWS * COLS; i++) {
    if (newCells[i].mine) continue
    let count = 0
    forEachNeighbor(i, (ni) => {
      if (newCells[ni].mine) count++
    })
    newCells[i].adjacent = count
  }
  cells.value = newCells
  gameState.value = 'ready'
  flagCount.value = 0
  time.value = 0
  if (timer) clearInterval(timer)
  timer = null
}

function forEachNeighbor(idx, fn) {
  const r = Math.floor(idx / COLS)
  const c = idx % COLS
  for (let dr = -1; dr <= 1; dr++) {
    for (let dc = -1; dc <= 1; dc++) {
      if (dr === 0 && dc === 0) continue
      const nr = r + dr
      const nc = c + dc
      if (nr >= 0 && nr < ROWS && nc >= 0 && nc < COLS) {
        fn(nr * COLS + nc)
      }
    }
  }
}

function reveal(idx) {
  if (gameState.value === 'over' || gameState.value === 'won') return
  const cell = cells.value[idx]
  if (cell.revealed || cell.flagged) return

  if (gameState.value === 'ready') {
    gameState.value = 'playing'
    // Make sure first click isn't a mine
    if (cell.mine) {
      initGame()
      return
    }
    timer = setInterval(() => { time.value++ }, 1000)
  }

  if (cell.mine) {
    // Game over
    cell.revealed = true
    cells.value.forEach((c, i) => { if (c.mine) c.revealed = true })
    gameState.value = 'over'
    if (timer) clearInterval(timer)
    return
  }

  // Reveal cell and flood fill empty
  revealFlood(idx)
  checkWin()
}

function revealFlood(idx) {
  const cell = cells.value[idx]
  if (cell.revealed || cell.flagged) return
  cell.revealed = true
  if (cell.adjacent === 0 && !cell.mine) {
    forEachNeighbor(idx, (ni) => revealFlood(ni))
  }
}

function flag(idx) {
  if (gameState.value === 'over' || gameState.value === 'won') return
  const cell = cells.value[idx]
  if (cell.revealed) return
  cell.flagged = !cell.flagged
  flagCount.value += cell.flagged ? 1 : -1
}

function checkWin() {
  const total = cells.value.length
  const revealed = cells.value.filter(c => c.revealed).length
  if (revealed === total - MINES) {
    gameState.value = 'won'
    if (timer) clearInterval(timer)
    // Auto-flag mines
    cells.value.forEach(c => { if (c.mine) c.flagged = true })
    flagCount.value = MINES
  }
}

onMounted(() => { initGame() })
onUnmounted(() => { if (timer) clearInterval(timer) })
</script>

<style scoped>
.mine-game {
  max-width: 420px;
  margin: 0 auto;
}
.mine-game__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.mine-game__header h2 { margin: 0; font-size: 1.4rem; }
.mine-game__header p { margin: 2px 0 0; font-size: 0.78rem; color: #888; }
.mine-game__info {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #1a1a2e;
  padding: 4px 12px;
  border-radius: 8px;
}
.mine-game__mines, .mine-game__time { font-size: 0.9rem; font-weight: bold; color: #e94560; }
.mine-game__restart {
  font-size: 1.3rem;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0 4px;
}
.mine-game__board {
  display: grid;
  gap: 2px;
  background: #16213e;
  padding: 4px;
  border-radius: 6px;
}
.mine-game__cell {
  aspect-ratio: 1;
  border: none;
  border-radius: 3px;
  background: #2d3a5e;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.1s;
  color: #fff;
}
.mine-game__cell:hover { background: #3d4a6e; }
.mine-game__cell--revealed { background: #0f3460; cursor: default; }
.mine-game__cell--mine { background: #e94560; }
.mine-game__cell--flagged { background: #2d3a5e; }
.mine-game__cell--n1 { color: #4fc3f7; }
.mine-game__cell--n2 { color: #81c784; }
.mine-game__cell--n3 { color: #e57373; }
.mine-game__cell--n4 { color: #9575cd; }
.mine-game__cell--n5 { color: #ff8a65; }
.mine-game__cell--n6 { color: #4dd0e1; }
.mine-game__cell--n7 { color: #f06292; }
.mine-game__cell--n8 { color: #a1887f; }
</style>
