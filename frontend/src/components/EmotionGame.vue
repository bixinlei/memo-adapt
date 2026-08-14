<template>
  <div class="emotion-game">
    <!-- 游戏标题和分数 -->
    <div class="game-header">
      <div class="game-title-row">
        <h2 class="game-title">🎮 情绪小游戏</h2>
        <div class="score-display">
          <span class="score-label">得分</span>
          <span class="score-value">{{ score }}</span>
        </div>
        <div class="high-score-display">
          <span class="hs-label">最高</span>
          <span class="hs-value">{{ highScore }}</span>
        </div>
      </div>
    </div>

    <!-- 游戏模式标签页 -->
    <div class="mode-tabs">
      <button
        v-for="mode in modes"
        :key="mode.key"
        :class="['mode-btn', { active: currentMode === mode.key }]"
        @click="switchMode(mode.key)"
      >
        <span class="mode-icon">{{ mode.icon }}</span>
        <span class="mode-label">{{ mode.label }}</span>
      </button>
    </div>

    <!-- ============ 模式1: 表情猜猜看 ============ -->
    <div v-if="currentMode === 'guess'" class="game-board guess-board">
      <div class="round-info">
        <span class="round-badge">第 {{ guessRound }} / {{ maxRounds }} 轮</span>
        <div class="timer-bar-container">
          <div class="timer-bar" :style="{ width: timerPercent + '%', background: timerColor }"></div>
        </div>
        <span class="timer-text">{{ timerRemaining }}s</span>
      </div>

      <div v-if="!guessStarted" class="guess-start">
        <div class="start-emoji-big">😊</div>
        <p class="start-desc">看表情选情绪，10秒内作答！</p>
        <button class="start-btn" @click="startGuessGame">开始游戏</button>
      </div>

      <template v-if="guessStarted && guessRound <= maxRounds">
        <div class="emoji-display" :class="{ correct: guessFeedback === 'correct', wrong: guessFeedback === 'wrong' }">
          <span class="current-emoji">{{ currentEmoji }}</span>
        </div>

        <div class="options-grid">
          <button
            v-for="(opt, idx) in currentOptions"
            :key="idx"
            :class="[
              'option-btn',
              { correct: guessFeedback === 'correct' && opt === currentCorrectAnswer },
              { wrong: guessFeedback === 'wrong' && selectedOption === opt }
            ]"
            :disabled="guessFeedback !== null"
            @click="submitGuess(opt)"
          >
            {{ opt }}
          </button>
        </div>

        <div class="feedback-area">
          <div v-if="guessFeedback === 'correct'" class="feedback correct-feedback">
            ✅ 答对了！+10分
          </div>
          <div v-else-if="guessFeedback === 'wrong'" class="feedback wrong-feedback">
            ❌ 答案是 "{{ currentCorrectAnswer }}"
          </div>
          <div v-else-if="guessFeedback === 'timeout'" class="feedback timeout-feedback">
            ⏰ 时间到！答案是 "{{ currentCorrectAnswer }}"
          </div>
        </div>
      </template>

      <div v-if="guessRound > maxRounds" class="guess-result">
        <div class="result-icon">🏆</div>
        <h3>游戏结束！</h3>
        <p class="result-score">最终得分：<strong>{{ score }}</strong></p>
        <p class="result-detail">{{ guessAccuracyText }}</p>
        <button class="start-btn" @click="resetGuessGame">再来一局</button>
      </div>
    </div>

    <!-- ============ 模式2: 表情模仿挑战 ============ -->
    <div v-if="currentMode === 'imitate'" class="game-board imitate-board">
      <div class="imitate-header">
        <div class="imitate-round">挑战 #{{ imitateRound }}</div>
        <div class="imitate-score">得分 {{ score }}</div>
      </div>

      <div v-if="imitateState === 'ready'" class="imitate-ready">
        <div class="ready-emoji">🎭</div>
        <p class="ready-text">准备好模仿表情了吗？</p>
        <button class="start-btn" @click="startImitateRound">开始挑战</button>
      </div>

      <template v-if="imitateState === 'showing'">
        <div class="imitate-showing">
          <div class="imitate-prompt">请做出这个表情：</div>
          <div class="imitate-emotion-name">{{ imitateCurrentEmotion }}</div>
          <div class="imitate-emoji-hint">{{ imitateCurrentEmoji }}</div>
          <div class="countdown-ring-container">
            <svg class="countdown-ring" viewBox="0 0 100 100">
              <circle class="ring-bg" cx="50" cy="50" r="42" />
              <circle
                class="ring-fill"
                cx="50" cy="50" r="42"
                :style="{ strokeDashoffset: ringOffset }"
              />
            </svg>
            <span class="countdown-number">{{ imitateCountdown }}</span>
          </div>
        </div>
      </template>

      <template v-if="imitateState === 'readyToConfirm'">
        <div class="imitate-confirm">
          <div class="imitate-prompt-small">挑战：{{ imitateCurrentEmotion }}</div>
          <div class="imitate-big-emoji">{{ imitateCurrentEmoji }}</div>
          <button class="confirm-btn" @click="confirmImitate">
            🎉 我做到了！
          </button>
        </div>
      </template>

      <template v-if="imitateState === 'result'">
        <div class="imitate-result">
          <div v-if="imitateSuccess" class="imitate-success">
            <div class="success-animation">🌟</div>
            <h3>{{ imitateMessage }}</h3>
            <p class="reaction-time">反应时间：{{ imitateReactionTime }}秒</p>
            <p class="reaction-score">+{{ imitateRoundScore }}分</p>
          </div>
          <div v-else class="imitate-fail">
            <div class="fail-animation">💪</div>
            <h3>下次一定行！</h3>
          </div>
          <button class="start-btn" @click="nextImitateRound">
            {{ imitateRound >= maxImitateRounds ? '查看结果' : '下一挑战' }}
          </button>
        </div>
      </template>

      <template v-if="imitateState === 'finished'">
        <div class="guess-result">
          <div class="result-icon">🎊</div>
          <h3>模仿挑战完成！</h3>
          <p class="result-score">最终得分：<strong>{{ score }}</strong></p>
          <p class="result-detail">{{ imitateFinalMessage }}</p>
          <button class="start-btn" @click="resetImitateGame">再来一次</button>
        </div>
      </template>
    </div>

    <!-- ============ 模式3: 记忆翻牌 ============ -->
    <div v-if="currentMode === 'memory'" class="game-board memory-board">
      <div class="memory-header">
        <div class="memory-stats">
          <span>尝试：{{ memoryAttempts }}</span>
          <span>配对：{{ memoryMatches }} / 6</span>
          <span>得分：{{ score }}</span>
        </div>
      </div>

      <div v-if="!memoryStarted" class="memory-start">
        <div class="start-emoji-big">🃏</div>
        <p class="start-desc">翻出相同的表情配对！</p>
        <button class="start-btn" @click="startMemoryGame">开始游戏</button>
      </div>

      <div v-if="memoryStarted" class="card-grid">
        <div
          v-for="(card, idx) in memoryCards"
          :key="idx"
          :class="['card', {
            flipped: card.flipped || card.matched,
            matched: card.matched,
            mismatch: card.mismatch
          }]"
          @click="flipCard(idx)"
        >
          <div class="card-inner">
            <div class="card-front">?</div>
            <div class="card-back">{{ card.emoji }}</div>
          </div>
        </div>
      </div>

      <div v-if="memoryWin" class="memory-win-overlay">
        <div class="win-content">
          <div class="win-icon">🎉</div>
          <h3>恭喜通关！</h3>
          <p>用了 {{ memoryAttempts }} 次尝试完成全部配对</p>
          <p class="win-score">得分：{{ score }}</p>
          <button class="start-btn" @click="resetMemoryGame">再来一局</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'

export default {
  name: 'EmotionGame',
  props: {
    emotion: {
      type: String,
      default: 'neutral'
    }
  },
  setup() {
    // ============ 通用状态 ============
    const score = ref(0)
    const highScore = ref(0)
    const currentMode = ref('guess')

    const modes = [
      { key: 'guess', label: '表情猜猜看', icon: '🤔' },
      { key: 'imitate', label: '表情模仿', icon: '🎭' },
      { key: 'memory', label: '记忆翻牌', icon: '🃏' }
    ]

    // ============ 从 localStorage 加载最高分 ============
    onMounted(() => {
      const saved = localStorage.getItem('emotion-game-highscore')
      if (saved) highScore.value = parseInt(saved, 10)
    })

    const saveHighScore = () => {
      if (score.value > highScore.value) {
        highScore.value = score.value
        localStorage.setItem('emotion-game-highscore', String(highScore.value))
      }
    }

    const switchMode = (mode) => {
      currentMode.value = mode
    }

    // ============ 模式1: 表情猜猜看 ============
    const emojiQuestions = [
      { emoji: '😊', answer: '开心' },
      { emoji: '😢', answer: '悲伤' },
      { emoji: '😠', answer: '愤怒' },
      { emoji: '😮', answer: '惊讶' },
      { emoji: '😨', answer: '恐惧' },
      { emoji: '🤢', answer: '厌恶' },
      { emoji: '😐', answer: '平静' },
      { emoji: '🥰', answer: '喜爱' }
    ]

    const allEmotionNames = ['开心', '悲伤', '愤怒', '惊讶', '恐惧', '厌恶', '平静', '喜爱']

    const guessRound = ref(1)
    const maxRounds = 10
    const guessStarted = ref(false)
    const timerRemaining = ref(10)
    const currentEmoji = ref('')
    const currentCorrectAnswer = ref('')
    const currentOptions = ref([])
    const guessFeedback = ref(null) // null | 'correct' | 'wrong' | 'timeout'
    const selectedOption = ref('')
    const guessCorrectCount = ref(0)
    let guessTimer = null

    const timerPercent = computed(() => (timerRemaining.value / 10) * 100)
    const timerColor = computed(() => {
      if (timerRemaining.value > 6) return '#4caf50'
      if (timerRemaining.value > 3) return '#ff9800'
      return '#f44336'
    })

    const guessAccuracyText = computed(() => {
      return `正确 ${guessCorrectCount.value} / ${maxRounds} 题`
    })

    const generateOptions = (correctAnswer) => {
      const others = allEmotionNames.filter(n => n !== correctAnswer)
      const shuffled = others.sort(() => Math.random() - 0.5).slice(0, 3)
      const options = [correctAnswer, ...shuffled]
      return options.sort(() => Math.random() - 0.5)
    }

    const generateQuestion = () => {
      const q = emojiQuestions[Math.floor(Math.random() * emojiQuestions.length)]
      currentEmoji.value = q.emoji
      currentCorrectAnswer.value = q.answer
      currentOptions.value = generateOptions(q.answer)
      guessFeedback.value = null
      selectedOption.value = ''
      timerRemaining.value = 10
    }

    const startGuessTimer = () => {
      clearInterval(guessTimer)
      guessTimer = setInterval(() => {
        timerRemaining.value--
        if (timerRemaining.value <= 0) {
          clearInterval(guessTimer)
          guessFeedback.value = 'timeout'
          setTimeout(() => nextGuessQuestion(), 1500)
        }
      }, 1000)
    }

    const startGuessGame = () => {
      score.value = 0
      guessRound.value = 1
      guessCorrectCount.value = 0
      guessStarted.value = true
      generateQuestion()
      startGuessTimer()
    }

    const submitGuess = (option) => {
      if (guessFeedback.value !== null) return
      clearInterval(guessTimer)
      selectedOption.value = option

      if (option === currentCorrectAnswer.value) {
        guessFeedback.value = 'correct'
        score.value += 10
        guessCorrectCount.value++
        saveHighScore()
      } else {
        guessFeedback.value = 'wrong'
      }
      setTimeout(() => nextGuessQuestion(), 1500)
    }

    const nextGuessQuestion = () => {
      guessRound.value++
      if (guessRound.value > maxRounds) {
        saveHighScore()
        return
      }
      generateQuestion()
      startGuessTimer()
    }

    const resetGuessGame = () => {
      clearInterval(guessTimer)
      guessStarted.value = false
      guessRound.value = 1
      guessCorrectCount.value = 0
      guessFeedback.value = null
    }

    // ============ 模式2: 表情模仿挑战 ============
    const imitateEmotions = [
      { name: '开心', emoji: '😊' },
      { name: '悲伤', emoji: '😢' },
      { name: '愤怒', emoji: '😠' },
      { name: '惊讶', emoji: '😮' },
      { name: '恐惧', emoji: '😨' },
      { name: '厌恶', emoji: '🤢' },
      { name: '平静', emoji: '😌' },
      { name: '喜爱', emoji: '🥰' }
    ]

    const imitateState = ref('ready') // ready | showing | readyToConfirm | result | finished
    const imitateRound = ref(1)
    const maxImitateRounds = 5
    const imitateCountdown = ref(5)
    const imitateCurrentEmotion = ref('')
    const imitateCurrentEmoji = ref('')
    const imitateReactionTime = ref(0)
    const imitateRoundScore = ref(0)
    const imitateSuccess = ref(false)
    const imitateMessage = ref('')
    const imitateStartTime = ref(0)
    let imitateTimer = null

    const encouragements = [
      '表情达人就是你！',
      '太棒了，满分表现！',
      '哇，表情包大师！',
      '天赋选手出现了！',
      '无人能敌的表情帝！',
      '好厉害，继续加油！',
      '完美的表情！',
      '你就是情绪大师！'
    ]

    const ringOffset = computed(() => {
      const circumference = 2 * Math.PI * 42
      return circumference * (1 - imitateCountdown.value / 5)
    })

    const imitateFinalMessage = computed(() => {
      if (score.value >= 40) return '🎉 表情之王！无人能敌！'
      if (score.value >= 30) return '👏 太厉害了！你是个表情天才！'
      if (score.value >= 20) return '😊 很不错的表现！继续练习！'
      return '💪 加油，多练几次会更好！'
    })

    const startImitateRound = () => {
      const idx = Math.floor(Math.random() * imitateEmotions.length)
      imitateCurrentEmotion.value = imitateEmotions[idx].name
      imitateCurrentEmoji.value = imitateEmotions[idx].emoji
      imitateCountdown.value = 5
      imitateState.value = 'showing'
      imitateSuccess.value = false
      imitateReactionTime.value = 0
      imitateRoundScore.value = 0

      let cd = 5
      clearInterval(imitateTimer)
      imitateTimer = setInterval(() => {
        cd--
        imitateCountdown.value = cd
        if (cd <= 0) {
          clearInterval(imitateTimer)
          imitateStartTime.value = Date.now()
          imitateState.value = 'readyToConfirm'
        }
      }, 1000)
    }

    const confirmImitate = () => {
      const elapsed = (Date.now() - imitateStartTime.value) / 1000
      imitateReactionTime.value = Math.round(elapsed * 10) / 10

      let baseScore = 20
      if (elapsed < 2) baseScore = 30
      else if (elapsed < 4) baseScore = 25
      else if (elapsed > 8) baseScore = 10

      imitateRoundScore.value = baseScore
      score.value += baseScore
      imitateSuccess.value = true
      imitateMessage.value = encouragements[Math.floor(Math.random() * encouragements.length)]
      imitateState.value = 'result'
      saveHighScore()
    }

    const nextImitateRound = () => {
      imitateRound.value++
      if (imitateRound.value > maxImitateRounds) {
        imitateState.value = 'finished'
        saveHighScore()
        return
      }
      startImitateRound()
    }

    const resetImitateGame = () => {
      clearInterval(imitateTimer)
      imitateState.value = 'ready'
      imitateRound.value = 1
      score.value = 0
    }

    // ============ 模式3: 记忆翻牌 ============
    const memoryEmojis = ['😊', '😢', '😠', '😮', '😨', '🤢']

    const memoryCards = ref([])
    const memoryStarted = ref(false)
    const memoryAttempts = ref(0)
    const memoryMatches = ref(0)
    const memoryWin = ref(false)
    const memoryFlipping = ref(false)
    let firstCard = null
    let secondCard = null

    const initMemoryCards = () => {
      const pairs = [...memoryEmojis, ...memoryEmojis]
      const shuffled = pairs.sort(() => Math.random() - 0.5)
      memoryCards.value = shuffled.map(emoji => ({
        emoji,
        flipped: false,
        matched: false,
        mismatch: false
      }))
    }

    const startMemoryGame = () => {
      score.value = 0
      memoryAttempts.value = 0
      memoryMatches.value = 0
      memoryWin.value = false
      memoryFlipping.value = false
      firstCard = null
      secondCard = null
      memoryStarted.value = true
      initMemoryCards()
    }

    const flipCard = (index) => {
      if (memoryFlipping.value) return
      const card = memoryCards.value[index]
      if (card.flipped || card.matched) return
      if (firstCard && secondCard) return

      card.flipped = true

      if (!firstCard) {
        firstCard = { index, card }
      } else {
        secondCard = { index, card }
        checkMatch()
      }
    }

    const checkMatch = () => {
      memoryFlipping.value = true
      memoryAttempts.value++

      const c1 = firstCard.card
      const c2 = secondCard.card

      if (c1.emoji === c2.emoji) {
        c1.matched = true
        c2.matched = true
        memoryMatches.value++
        score.value += 20
        saveHighScore()
        firstCard = null
        secondCard = null
        memoryFlipping.value = false

        if (memoryMatches.value >= 6) {
          memoryWin.value = true
          score.value += 50
          saveHighScore()
        }
      } else {
        c1.mismatch = true
        c2.mismatch = true
        setTimeout(() => {
          c1.flipped = false
          c2.flipped = false
          c1.mismatch = false
          c2.mismatch = false
          firstCard = null
          secondCard = null
          memoryFlipping.value = false
        }, 800)
      }
    }

    const resetMemoryGame = () => {
      memoryStarted.value = false
      memoryCards.value = []
      memoryAttempts.value = 0
      memoryMatches.value = 0
      memoryWin.value = false
      score.value = 0
      firstCard = null
      secondCard = null
    }

    // ============ 清理定时器 ============
    onUnmounted(() => {
      clearInterval(guessTimer)
      clearInterval(imitateTimer)
    })

    return {
      modes,
      currentMode,
      score,
      highScore,
      switchMode,
      // Guess
      guessRound,
      maxRounds,
      guessStarted,
      timerRemaining,
      timerPercent,
      timerColor,
      currentEmoji,
      currentOptions,
      guessFeedback,
      selectedOption,
      guessAccuracyText,
      startGuessGame,
      submitGuess,
      resetGuessGame,
      currentCorrectAnswer,
      // Imitate
      imitateState,
      imitateRound,
      maxImitateRounds,
      imitateCountdown,
      imitateCurrentEmotion,
      imitateCurrentEmoji,
      imitateReactionTime,
      imitateRoundScore,
      imitateSuccess,
      imitateMessage,
      ringOffset,
      imitateFinalMessage,
      startImitateRound,
      confirmImitate,
      nextImitateRound,
      resetImitateGame,
      // Memory
      memoryCards,
      memoryStarted,
      memoryAttempts,
      memoryMatches,
      memoryWin,
      flipCard,
      startMemoryGame,
      resetMemoryGame
    }
  }
}
</script>

<style scoped>
.emotion-game {
  font-family: 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #fff;
  user-select: none;
}

/* ============ 头部 ============ */
.game-header {
  margin-bottom: 16px;
}

.game-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.game-title {
  margin: 0;
  font-size: 22px;
  font-weight: 700;
  background: linear-gradient(135deg, #f093fb, #f5576c, #4facfe);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  flex: 1;
}

.score-display,
.high-score-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.score-label,
.hs-label {
  font-size: 11px;
  opacity: 0.5;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.score-value {
  font-size: 24px;
  font-weight: 700;
  color: #f9d423;
}

.hs-value {
  font-size: 16px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.6);
}

/* ============ 模式标签页 ============ */
.mode-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.mode-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 14px;
  font-family: inherit;
  flex: 1;
  justify-content: center;
}

.mode-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.mode-btn.active {
  background: linear-gradient(135deg, rgba(240, 147, 251, 0.2), rgba(245, 87, 108, 0.2));
  color: #fff;
  border-color: rgba(245, 87, 108, 0.3);
  box-shadow: 0 0 20px rgba(245, 87, 108, 0.1);
}

.mode-icon {
  font-size: 18px;
}

/* ============ 通用游戏面板 ============ */
.game-board {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 24px;
  min-height: 320px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

/* ============ 公共组件 ============ */
.start-btn {
  padding: 12px 32px;
  border: none;
  border-radius: 50px;
  background: linear-gradient(135deg, #f093fb, #f5576c);
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: inherit;
  box-shadow: 0 4px 15px rgba(245, 87, 108, 0.3);
}

.start-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 87, 108, 0.4);
}

.start-btn:active {
  transform: translateY(0);
}

.start-emoji-big {
  font-size: 64px;
  margin-bottom: 12px;
  animation: bounce 1.5s ease infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.start-desc {
  opacity: 0.6;
  margin-bottom: 20px;
  font-size: 15px;
}

/* ============ 模式1: 猜猜看 ============ */
.round-info {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  margin-bottom: 20px;
}

.round-badge {
  background: rgba(255, 255, 255, 0.1);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
  white-space: nowrap;
}

.timer-bar-container {
  flex: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  overflow: hidden;
}

.timer-bar {
  height: 100%;
  border-radius: 3px;
  transition: width 1s linear, background 0.5s ease;
}

.timer-text {
  font-size: 14px;
  font-weight: 600;
  min-width: 30px;
  text-align: right;
}

.emoji-display {
  width: 120px;
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 50%;
  margin-bottom: 24px;
  transition: all 0.3s ease;
  border: 3px solid transparent;
}

.emoji-display.correct {
  border-color: #4caf50;
  box-shadow: 0 0 30px rgba(76, 175, 80, 0.3);
  animation: pulseGreen 0.4s ease;
}

.emoji-display.wrong {
  border-color: #f44336;
  box-shadow: 0 0 30px rgba(244, 67, 54, 0.3);
  animation: shake 0.4s ease;
}

@keyframes pulseGreen {
  0% { transform: scale(1); }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); }
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20% { transform: translateX(-8px); }
  40% { transform: translateX(8px); }
  60% { transform: translateX(-5px); }
  80% { transform: translateX(5px); }
}

.current-emoji {
  font-size: 56px;
}

.options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  width: 100%;
  max-width: 360px;
  margin-bottom: 16px;
}

.option-btn {
  padding: 14px;
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.04);
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: inherit;
}

.option-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.option-btn:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.option-btn.correct {
  border-color: #4caf50 !important;
  background: rgba(76, 175, 80, 0.2) !important;
  animation: pulseGreen 0.4s ease;
}

.option-btn.wrong {
  border-color: #f44336 !important;
  background: rgba(244, 67, 54, 0.2) !important;
  animation: shake 0.4s ease;
}

.feedback-area {
  height: 32px;
  display: flex;
  align-items: center;
}

.feedback {
  font-size: 15px;
  font-weight: 500;
  padding: 6px 16px;
  border-radius: 20px;
}

.correct-feedback {
  color: #81c784;
  background: rgba(76, 175, 80, 0.1);
}

.wrong-feedback {
  color: #e57373;
  background: rgba(244, 67, 54, 0.1);
}

.timeout-feedback {
  color: #ffb74d;
  background: rgba(255, 152, 0, 0.1);
}

.guess-result {
  text-align: center;
}

.result-icon {
  font-size: 64px;
  margin-bottom: 12px;
}

.result-score {
  font-size: 20px;
  margin: 8px 0;
}

.result-score strong {
  color: #f9d423;
  font-size: 28px;
}

.result-detail {
  opacity: 0.6;
  margin-bottom: 20px;
}

/* ============ 模式2: 模仿挑战 ============ */
.imitate-header {
  display: flex;
  justify-content: space-between;
  width: 100%;
  margin-bottom: 20px;
  font-size: 14px;
  opacity: 0.7;
}

.imitate-ready {
  text-align: center;
}

.ready-emoji {
  font-size: 64px;
  margin-bottom: 12px;
}

.ready-text {
  margin-bottom: 20px;
}

.imitate-showing {
  text-align: center;
}

.imitate-prompt {
  font-size: 14px;
  opacity: 0.6;
  margin-bottom: 8px;
}

.imitate-emotion-name {
  font-size: 40px;
  font-weight: 700;
  margin-bottom: 4px;
  background: linear-gradient(135deg, #f9d423, #f83600);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.imitate-emoji-hint {
  font-size: 32px;
  margin-bottom: 20px;
  opacity: 0.5;
}

.countdown-ring-container {
  position: relative;
  width: 80px;
  height: 80px;
  margin: 0 auto;
}

.countdown-ring {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.ring-bg {
  fill: none;
  stroke: rgba(255, 255, 255, 0.1);
  stroke-width: 8;
}

.ring-fill {
  fill: none;
  stroke: #f9d423;
  stroke-width: 8;
  stroke-dasharray: 263.9;
  stroke-dashoffset: 0;
  stroke-linecap: round;
  transition: stroke-dashoffset 1s linear;
}

.countdown-number {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 28px;
  font-weight: 700;
  color: #f9d423;
}

.imitate-confirm {
  text-align: center;
}

.imitate-prompt-small {
  font-size: 14px;
  opacity: 0.6;
  margin-bottom: 8px;
}

.imitate-big-emoji {
  font-size: 80px;
  margin-bottom: 24px;
  animation: pulse 1.5s ease infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.confirm-btn {
  padding: 16px 40px;
  border: none;
  border-radius: 50px;
  background: linear-gradient(135deg, #4facfe, #00f2fe);
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: inherit;
  box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3);
  animation: pulse 2s ease infinite;
}

.confirm-btn:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: 0 6px 20px rgba(79, 172, 254, 0.4);
}

.imitate-result {
  text-align: center;
}

.success-animation,
.fail-animation {
  font-size: 64px;
  margin-bottom: 12px;
  animation: bounce 1s ease infinite;
}

.reaction-time {
  font-size: 14px;
  opacity: 0.6;
}

.reaction-score {
  font-size: 24px;
  font-weight: 700;
  color: #f9d423;
  margin-bottom: 20px;
}

/* ============ 模式3: 记忆翻牌 ============ */
.memory-header {
  width: 100%;
  margin-bottom: 16px;
}

.memory-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  font-size: 14px;
  opacity: 0.7;
}

.memory-start {
  text-align: center;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  width: 100%;
  max-width: 360px;
  margin: 0 auto;
}

.card {
  aspect-ratio: 1;
  perspective: 600px;
  cursor: pointer;
}

.card.flipped .card-inner,
.card.matched .card-inner {
  transform: rotateY(180deg);
}

.card.mismatch .card-inner {
  animation: cardShake 0.4s ease;
}

@keyframes cardShake {
  0%, 100% { transform: rotateY(180deg) translateX(0); }
  25% { transform: rotateY(180deg) translateX(-6px); }
  75% { transform: rotateY(180deg) translateX(6px); }
}

.card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  transition: transform 0.5s ease;
  transform-style: preserve-3d;
}

.card-front,
.card-back {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  backface-visibility: hidden;
  font-size: 32px;
}

.card-front {
  background: linear-gradient(135deg, rgba(240, 147, 251, 0.2), rgba(79, 172, 254, 0.2));
  border: 2px solid rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.3);
  font-size: 36px;
  font-weight: 700;
}

.card-back {
  background: rgba(255, 255, 255, 0.08);
  border: 2px solid rgba(255, 255, 255, 0.12);
  transform: rotateY(180deg);
}

.card.matched .card-back {
  border-color: rgba(76, 175, 80, 0.3);
  background: rgba(76, 175, 80, 0.1);
  box-shadow: 0 0 15px rgba(76, 175, 80, 0.2);
}

.memory-win-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.win-content {
  background: rgba(30, 30, 50, 0.95);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  padding: 40px;
  text-align: center;
  max-width: 360px;
  animation: popIn 0.4s ease;
}

@keyframes popIn {
  0% { transform: scale(0.8); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}

.win-icon {
  font-size: 72px;
  margin-bottom: 12px;
}

.win-content h3 {
  margin: 0 0 8px;
  font-size: 24px;
}

.win-score {
  font-size: 28px;
  font-weight: 700;
  color: #f9d423;
  margin: 12px 0 20px;
}

/* ============ 响应式 ============ */
@media (max-width: 480px) {
  .game-title {
    font-size: 18px;
  }

  .mode-btn {
    padding: 8px 12px;
    font-size: 12px;
  }

  .game-board {
    padding: 16px;
    min-height: 260px;
  }

  .options-grid {
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .option-btn {
    padding: 12px;
    font-size: 14px;
  }

  .card-grid {
    gap: 8px;
    max-width: 300px;
  }

  .imitate-emotion-name {
    font-size: 32px;
  }
}
</style>
