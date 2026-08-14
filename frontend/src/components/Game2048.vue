<template>
  <div class="game2048" @keydown="handleKey" tabindex="0" ref="gameRef">
    <div class="game2048__header">
      <div>
        <h2>2048</h2>
        <p>方向键移动数字，合并到2048！</p>
      </div>
      <div class="game2048__scores">
        <div class="game2048__score-box">
          <span class="game2048__score-label">分数</span>
          <span class="game2048__score-value">{{ score }}</span>
        </div>
        <div class="game2048__score-box">
          <span class="game2048__score-label">最高</span>
          <span class="game2048__score-value">{{ bestScore }}</span>
        </div>
      </div>
    </div>

    <div class="game2048__board">
      <div v-for="(row, i) in grid" :key="i" class="game2048__row">
        <div v-for="(cell, j) in row" :key="j" class="game2048__cell"
          :class="'game2048__cell--' + cell">
          <span v-if="cell">{{ cell }}</span>
        </div>
      </div>
      <!-- Game over overlay -->
      <div v-if="gameOver" class="game2048__overlay">
        <div class="game2048__overlay-text">游戏结束</div>
        <button class="game2048__restart-btn" @click="restart">再来一局</button>
      </div>
      <!-- Win overlay -->
      <div v-if="won && !gameOver" class="game2048__overlay game2048__overlay--win">
        <div class="game2048__overlay-text">🎉 你赢了！</div>
        <button class="game2048__restart-btn" @click="continueGame">继续</button>
      </div>
    </div>

    <div class="game2048__controls">
      <button class="game2048__btn" @click="restart">🔄 重新开始</button>
      <div class="game2048__arrows">
        <button class="game2048__arrow" @click="move('up')">⬆</button>
        <div>
          <button class="game2048__arrow" @click="move('left')">⬅</button>
          <button class="game2048__arrow" @click="move('down')">⬇</button>
          <button class="game2048__arrow" @click="move('right')">➡</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const SIZE = 4
const gameRef = ref(null)
const grid = ref(initGrid())
const score = ref(0)
const bestScore = ref(parseInt(localStorage.getItem('game2048_best') || '0'))
const gameOver = ref(false)
const won = ref(false)

function initGrid() {
  return Array.from({ length: SIZE }, () => Array(SIZE).fill(0))
}

function addRandomTile() {
  const empty = []
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      if (grid.value[i][j] === 0) empty.push([i, j])
    }
  }
  if (empty.length === 0) return
  const [r, c] = empty[Math.floor(Math.random() * empty.length)]
  grid.value[r][c] = Math.random() < 0.9 ? 2 : 4
}

function slide(row) {
  const filtered = row.filter(v => v !== 0)
  const newRow = []
  let scoreAdd = 0
  for (let i = 0; i < filtered.length; i++) {
    if (i + 1 < filtered.length && filtered[i] === filtered[i + 1]) {
      newRow.push(filtered[i] * 2)
      scoreAdd += filtered[i] * 2
      i++
    } else {
      newRow.push(filtered[i])
    }
  }
  while (newRow.length < SIZE) newRow.push(0)
  return { row: newRow, score: scoreAdd }
}

function move(direction) {
  if (gameOver.value) return
  let changed = false
  let totalScore = 0
  const oldGrid = JSON.stringify(grid.value)

  for (let i = 0; i < SIZE; i++) {
    let row
    if (direction === 'left') {
      row = grid.value[i]
    } else if (direction === 'right') {
      row = grid.value[i].slice().reverse()
    } else if (direction === 'up') {
      row = grid.value.map(r => r[i])
    } else {
      row = grid.value.map(r => r[i]).reverse()
    }

    const result = slide(row)
    totalScore += result.score

    if (direction === 'left') {
      grid.value[i] = result.row
    } else if (direction === 'right') {
      grid.value[i] = result.row.reverse()
    } else if (direction === 'up') {
      for (let j = 0; j < SIZE; j++) grid.value[j][i] = result.row[j]
    } else {
      for (let j = 0; j < SIZE; j++) grid.value[j][i] = result.row.reverse()[j]
    }
  }

  changed = JSON.stringify(grid.value) !== oldGrid
  if (changed) {
    score.value += totalScore
    if (score.value > bestScore.value) {
      bestScore.value = score.value
      localStorage.setItem('game2048_best', bestScore.value.toString())
    }
    addRandomTile()

    // Check win
    for (let i = 0; i < SIZE; i++) {
      for (let j = 0; j < SIZE; j++) {
        if (grid.value[i][j] === 2048) won.value = true
      }
    }

    // Check game over
    if (!canMove()) gameOver.value = true
  }
}

function canMove() {
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      if (grid.value[i][j] === 0) return true
      if (j < SIZE - 1 && grid.value[i][j] === grid.value[i][j + 1]) return true
      if (i < SIZE - 1 && grid.value[i][j] === grid.value[i + 1][j]) return true
    }
  }
  return false
}

function handleKey(e) {
  const keyMap = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }
  if (keyMap[e.key]) {
    e.preventDefault()
    move(keyMap[e.key])
  }
}

function restart() {
  grid.value = initGrid()
  score.value = 0
  gameOver.value = false
  won.value = false
  addRandomTile()
  addRandomTile()
  gameRef.value?.focus()
}

function continueGame() {
  won.value = false
  gameRef.value?.focus()
}

onMounted(() => {
  restart()
  gameRef.value?.focus()
})
</script>

<style scoped>
.game2048 {
  max-width: 420px;
  margin: 0 auto;
  outline: none;
  user-select: none;
}
.game2048__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.game2048__header h2 {
  margin: 0;
  font-size: 1.6rem;
  background: linear-gradient(135deg, #f5af19, #f12711);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.game2048__header p {
  margin: 2px 0 0;
  font-size: 0.78rem;
  color: #888;
}
.game2048__scores {
  display: flex;
  gap: 8px;
}
.game2048__score-box {
  background: #bbada0;
  border-radius: 6px;
  padding: 6px 14px;
  text-align: center;
  min-width: 60px;
}
.game2048__score-label {
  display: block;
  font-size: 0.7rem;
  color: #eee4da;
  text-transform: uppercase;
}
.game2048__score-value {
  display: block;
  font-size: 1.2rem;
  font-weight: bold;
  color: #fff;
}
.game2048__board {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px;
  background: #bbada0;
  border-radius: 8px;
  aspect-ratio: 1;
}
.game2048__row {
  display: flex;
  gap: 8px;
  flex: 1;
}
.game2048__cell {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(238, 228, 218, 0.35);
  border-radius: 4px;
  font-weight: bold;
  font-size: 1.5rem;
  transition: all 0.1s;
}
.game2048__cell span {
  animation: pop 0.15s ease;
}
@keyframes pop {
  0% { transform: scale(0.8); }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); }
}
.game2048__cell--2 { background: #eee4da; color: #776e65; }
.game2048__cell--4 { background: #ede0c8; color: #776e65; }
.game2048__cell--8 { background: #f2b179; color: #f9f6f2; }
.game2048__cell--16 { background: #f59563; color: #f9f6f2; }
.game2048__cell--32 { background: #f67c5f; color: #f9f6f2; }
.game2048__cell--64 { background: #f65e3b; color: #f9f6f2; }
.game2048__cell--128 { background: #edcf72; color: #f9f6f2; font-size: 1.2rem; }
.game2048__cell--256 { background: #edcc61; color: #f9f6f2; font-size: 1.2rem; }
.game2048__cell--512 { background: #edc850; color: #f9f6f2; font-size: 1.2rem; }
.game2048__cell--1024 { background: #edc53f; color: #f9f6f2; font-size: 1rem; }
.game2048__cell--2048 { background: #edc22e; color: #f9f6f2; font-size: 1rem; box-shadow: 0 0 30px 10px rgba(243,215,116,0.4); }

.game2048__overlay {
  position: absolute;
  inset: 0;
  background: rgba(238, 228, 218, 0.73);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  gap: 16px;
  z-index: 10;
}
.game2048__overlay--win {
  background: rgba(237, 194, 46, 0.5);
}
.game2048__overlay-text {
  font-size: 2rem;
  font-weight: bold;
  color: #776e65;
}
.game2048__restart-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 6px;
  background: #8f7a66;
  color: #f9f6f2;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.2s;
}
.game2048__restart-btn:hover { background: #9f8b77; }

.game2048__controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  gap: 12px;
}
.game2048__btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  background: var(--emotion-primary, #667eea);
  color: #fff;
  cursor: pointer;
  font-size: 0.9rem;
}
.game2048__arrows {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}
.game2048__arrows > div {
  display: flex;
  gap: 4px;
}
.game2048__arrow {
  width: 40px;
  height: 40px;
  border: none;
  border-radius: 6px;
  background: #cdc1b4;
  font-size: 1.2rem;
  cursor: pointer;
  transition: background 0.15s;
  display: flex;
  align-items: center;
  justify-content: center;
}
.game2048__arrow:hover { background: #bbada0; }
.game2048__arrow:active { transform: scale(0.95); }
</style>
