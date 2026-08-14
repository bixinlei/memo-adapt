<template>
  <div class="entertainment-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <EmotionParticles :emotion="emotionStore.currentEmotion" class="entertainment__particles-bg" />
      <div class="page-content">
        <!-- Page Header -->
        <div class="entertainment__header">
          <h1 class="entertainment__title">🎭 娱乐中心</h1>
          <p class="entertainment__subtitle">用音乐放松心情，用游戏感知情绪</p>
        </div>

        <!-- Tab Switcher -->
        <el-tabs v-model="activeTab" class="entertainment__tabs" stretch>
          <el-tab-pane label="🎵 音乐" name="music" :lazy="true">
            <MusicPlayer :emotion="emotionStore.currentEmotion" />
          </el-tab-pane>
          <el-tab-pane label="🎮 游戏" name="game" :lazy="true">
            <EmotionGame />
          </el-tab-pane>
          <el-tab-pane label="🎯 在线游戏" name="online" :lazy="true">
            <div class="online-games">
              <h2 class="online-games__title">🎮 在线小游戏</h2>
              <p class="online-games__desc">放松心情，玩个小游戏吧</p>

              <!-- Embedded Games -->
              <div class="online-games__embedded">
                <div class="online-games__game-selector">
                  <button v-for="g in gameList" :key="g.id"
                    :class="['online-games__game-tab', { active: currentGame === g.id }]"
                    @click="currentGame = g.id">
                    <span>{{ g.icon }}</span>
                    <span>{{ g.name }}</span>
                  </button>
                </div>
                <div class="online-games__game-area">
                  <Game2048 v-if="currentGame === '2048'" />
                  <SnakeGame v-if="currentGame === 'snake'" />
                  <MineSweeper v-if="currentGame === 'mine'" />
                </div>
              </div>

              <h3 style="margin-top:28px">🌐 国内游戏平台推荐</h3>
              <div class="online-games__grid">
                <a href="https://www.4399.com" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">🎮</div>
                  <div class="online-games__card-info">
                    <h3>4399小游戏</h3>
                    <p>国内最大小游戏平台</p>
                    <span class="online-games__tag">综合</span>
                  </div>
                </a>
                <a href="https://www.7k7k.com" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">🎯</div>
                  <div class="online-games__card-info">
                    <h3>7k7k小游戏</h3>
                    <p>热门在线小游戏大全</p>
                    <span class="online-games__tag">综合</span>
                  </div>
                </a>
                <a href="https://www.17173.com" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">🕹️</div>
                  <div class="online-games__card-info">
                    <h3>17173游戏</h3>
                    <p>专业游戏门户网站</p>
                    <span class="online-games__tag">综合</span>
                  </div>
                </a>
                <a href="https://www.yy.com" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">🎤</div>
                  <div class="online-games__card-info">
                    <h3>YY游戏</h3>
                    <p>网页游戏联运平台</p>
                    <span class="online-games__tag">页游</span>
                  </div>
                </a>
                <a href="https://www.taptap.cn" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">📱</div>
                  <div class="online-games__card-info">
                    <h3>TapTap</h3>
                    <p>发现好游戏</p>
                    <span class="online-games__tag">手游</span>
                  </div>
                </a>
                <a href="https://www.bilibili.com/game" target="_blank" class="online-games__card">
                  <div class="online-games__card-icon">📺</div>
                  <div class="online-games__card-info">
                    <h3>B站游戏中心</h3>
                    <p>B站游戏专区</p>
                    <span class="online-games__tag">社区</span>
                  </div>
                </a>
              </div>

              <div class="online-games__tip">
                💡 点击卡片打开国内游戏平台，或者直接在上方玩内嵌的2048！
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useEmotionStore } from '@/stores/emotion'

import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
import MusicPlayer from '@/components/MusicPlayer.vue'
import EmotionGame from '@/components/EmotionGame.vue'
import Game2048 from '@/components/Game2048.vue'
import SnakeGame from '@/components/SnakeGame.vue'
import MineSweeper from '@/components/MineSweeper.vue'
import EmotionParticles from '@/components/EmotionParticles.vue'

const emotionStore = useEmotionStore()
const activeTab = ref('music')
const currentGame = ref('2048')
const gameList = [
  { id: '2048', icon: '🎲', name: '2048' },
  { id: 'snake', icon: '🐍', name: '贪吃蛇' },
  { id: 'mine', icon: '💣', name: '扫雷' },
]
</script>

<style lang="scss" scoped>
.entertainment-layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg-primary);
}

.page-container {
  flex: 1;
  margin-left: var(--sidebar-width);
  position: relative;
  overflow: hidden;
}

.entertainment {
  &__particles-bg {
    position: fixed;
    top: 0;
    left: var(--sidebar-width);
    width: calc(100% - var(--sidebar-width));
    height: 100%;
    z-index: 0;
    pointer-events: none;
    opacity: 0.35;
  }

  &__header {
    position: relative;
    z-index: 1;
    text-align: center;
    padding: 32px 20px 8px;
  }

  &__title {
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0 0 6px;
    letter-spacing: 1px;
  }

  &__subtitle {
    font-size: 0.9rem;
    color: var(--text-muted);
    margin: 0;
  }

  &__tabs {
    position: relative;
    z-index: 1;
    margin-top: 8px;
    padding: 0 20px 20px;

    :deep(.el-tabs__header) {
      margin-bottom: 20px;
      border-bottom: 1px solid var(--border-color);
    }

    :deep(.el-tabs__item) {
      font-size: 1rem;
      font-weight: 600;
      color: var(--text-secondary);
      height: 48px;
      line-height: 48px;
      transition: color var(--transition-fast);

      &:hover {
        color: var(--emotion-primary);
      }

      &.is-active {
        color: var(--emotion-primary);
      }
    }

    :deep(.el-tabs__active-bar) {
      background: var(--emotion-gradient);
      height: 3px;
    }
  }
}

@media (max-width: 768px) {
  .page-container {
    margin-left: 0;
  }

  .entertainment__particles-bg {
    left: 0;
    width: 100%;
  }

  .entertainment__header {
    padding-top: 80px;
  }

  .entertainment__title {
    font-size: 1.4rem;
  }
}

// Online Games Section
.online-games {
  padding: 20px 0;

  &__embedded {
    background: var(--el-bg-color);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    border: 1px solid var(--border-color, rgba(255,255,255,0.08));
  }

  &__game-selector {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
    flex-wrap: wrap;
  }

  &__game-tab {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 18px;
    border: 2px solid transparent;
    border-radius: 10px;
    background: var(--el-bg-color-page);
    color: var(--text-primary);
    cursor: pointer;
    font-size: 0.9rem;
    transition: all 0.2s;

    &:hover {
      border-color: var(--emotion-primary, #667eea);
    }
    &.active {
      border-color: var(--emotion-primary, #667eea);
      background: var(--emotion-primary, #667eea)15;
    }
  }

  &__game-area {
    min-height: 200px;
  }

  &__title {
    font-size: 1.4rem;
    margin-bottom: 4px;
  }

  &__desc {
    color: var(--text-secondary);
    margin-bottom: 20px;
    font-size: 0.9rem;
  }

  &__grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
  }

  &__card {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
    background: var(--el-bg-color);
    border-radius: 12px;
    border: 1px solid var(--border-color, rgba(255,255,255,0.08));
    text-decoration: none;
    color: inherit;
    transition: all 0.3s ease;
    cursor: pointer;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 30px rgba(0,0,0,0.15);
      border-color: var(--emotion-primary, #667eea);
    }

    &-icon {
      font-size: 2.5rem;
      flex-shrink: 0;
    }

    &-info {
      h3 {
        margin: 0 0 2px;
        font-size: 1rem;
      }
      p {
        margin: 0 0 6px;
        color: var(--text-secondary);
        font-size: 0.85rem;
      }
    }
  }

  &__tag {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.75rem;
    background: var(--emotion-primary, #667eea)22;
    color: var(--emotion-primary, #667eea);
  }

  &__section {
    margin-bottom: 20px;

    h3 {
      font-size: 1rem;
      margin-bottom: 12px;
    }
  }

  &__links {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }

  &__tip {
    margin-top: 20px;
    padding: 12px 16px;
    background: var(--emotion-primary, #667eea)11;
    border-radius: 8px;
    font-size: 0.85rem;
    color: var(--text-secondary);
    border: 1px solid var(--emotion-primary, #667eea)22;
  }
}
</style>
