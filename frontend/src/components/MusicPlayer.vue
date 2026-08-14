<template>
  <div class="music-player">
    <div class="player-glass">
      <!-- ========== 顶部：标签导航 + 搜索 ========== -->
      <div class="top-bar">
        <div class="main-tabs">
          <button
            v-for="tab in mainTabs"
            :key="tab.key"
            :class="['tab-btn', { active: currentTab === tab.key }]"
            @click="switchTab(tab.key)"
          >
            <span class="tab-icon" v-html="tab.icon"></span>
            <span class="tab-label">{{ tab.label }}</span>
          </button>
        </div>
        <div class="search-area" v-if="currentTab !== 'search'">
          <button class="search-toggle" @click="switchTab('search')" title="搜索">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
              <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- ========== 内容区域 ========== -->
      <div class="content-area">

        <!-- ===== 标签页：推荐 ===== -->
        <div v-show="currentTab === 'recommend'" class="tab-panel tab-recommend">
          <div class="section-header">
            <h3 class="section-title">🎵 今日推荐</h3>
            <span class="section-sub">根据你的情绪「{{ emotionLabel }}」量身推荐</span>
          </div>
          <div class="recommend-cards">
            <div
              v-for="(song, idx) in recommendSongs"
              :key="song.id"
              class="recommend-card"
              :style="{ background: getSongGradient(song.emotion), animationDelay: idx * 0.08 + 's' }"
              @click="playSongFromDb(song)"
            >
              <div class="card-icon">{{ getEmojiByEmotion(song.emotion) }}</div>
              <div class="card-info">
                <div class="card-title">{{ song.title }}</div>
                <div class="card-artist">{{ song.artist }}</div>
              </div>
              <div class="card-play-hint">▶</div>
            </div>
          </div>

          <div class="section-header" style="margin-top: 20px;">
            <h3 class="section-title">❤️ 你可能喜欢</h3>
          </div>
          <div class="maybe-like">
            <div
              v-for="(song, idx) in maybeLikeSongs"
              :key="song.id"
              class="maybe-item"
              @click="playSongFromDb(song)"
            >
              <div class="maybe-num">{{ idx + 1 }}</div>
              <div class="maybe-info">
                <div class="maybe-title">{{ song.title }}</div>
                <div class="maybe-artist">{{ song.artist }}</div>
              </div>
              <div class="maybe-duration">{{ formatTimeDisplay(song.duration) }}</div>
            </div>
          </div>
        </div>

        <!-- ===== 标签页：歌单 ===== -->
        <div v-show="currentTab === 'playlists'" class="tab-panel tab-playlists">
          <div class="section-header">
            <h3 class="section-title">📋 情绪歌单</h3>
            <span class="section-sub">选择适合你心情的歌单</span>
          </div>
          <div class="playlist-grid">
            <div
              v-for="pl in emotionPlaylists"
              :key="pl.key"
              :class="['playlist-card', { active: currentPlaylistKey === pl.key }]"
              :style="{ background: gradientMap[pl.key] }"
              @click="selectEmotionPlaylist(pl.key)"
            >
              <div class="pl-emoji">{{ pl.emoji }}</div>
              <div class="pl-name">{{ pl.name }}</div>
              <div class="pl-count">{{ pl.songs.length }} 首</div>
              <div v-if="currentPlaylistKey === pl.key" class="pl-active-badge">正在播放</div>
            </div>
          </div>

          <div class="playlist-songs">
            <div class="playlist-songs-header">
              <h4>{{ currentPlaylistTitle }}</h4>
              <span class="song-count">{{ currentPlaylistSongs.length }} 首歌曲</span>
            </div>
            <div class="song-list">
              <div
                v-for="(song, idx) in currentPlaylistSongs"
                :key="song.id"
                :class="['song-item', { active: nowPlayingId === song.id }]"
                @click="playSongFromDb(song)"
              >
                <div class="song-number">{{ idx + 1 }}</div>
                <div class="song-cover-mini" :style="{ background: getSongGradient(song.emotion) }">
                  <span>{{ song.title.charAt(0) }}</span>
                </div>
                <div class="song-info">
                  <span class="song-title">{{ song.title }}</span>
                  <span class="song-artist">{{ song.artist }}</span>
                </div>
                <span class="song-tag" :style="{ background: getTagColor(song.emotion) }">{{ getEmotionLabel(song.emotion) }}</span>
                <span class="song-duration">{{ formatTimeDisplay(song.duration) }}</span>
                <div v-if="nowPlayingId === song.id && isPlaying" class="playing-indicator">
                  <span class="eq-bar" v-for="i in 4" :key="i" :style="{ animationDelay: i * 0.12 + 's' }"></span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ===== 标签页：排行榜 ===== -->
        <div v-show="currentTab === 'chart'" class="tab-panel tab-chart">
          <div class="section-header">
            <h3 class="section-title">🏆 音乐排行榜</h3>
          </div>
          <div class="chart-tabs">
            <button
              v-for="ct in chartTabs"
              :key="ct.key"
              :class="['chart-tab-btn', { active: currentChart === ct.key }]"
              @click="currentChart = ct.key"
            >{{ ct.label }}</button>
          </div>
          <div class="chart-list">
            <div
              v-for="(song, idx) in chartSongs"
              :key="song.id"
              :class="['chart-item', { 'top-three': idx < 3, active: nowPlayingId === song.id }]"
              :style="{ animationDelay: idx * 0.05 + 's' }"
              @click="playSongFromDb(song)"
            >
              <div class="chart-rank">
                <span v-if="idx < 3" class="rank-medal">{{ ['🥇', '🥈', '🥉'][idx] }}</span>
                <span v-else class="rank-num">{{ idx + 1 }}</span>
              </div>
              <div class="chart-cover" :style="{ background: getSongGradient(song.emotion) }">
                {{ song.title.charAt(0) }}
              </div>
              <div class="chart-info">
                <div class="chart-title">{{ song.title }}</div>
                <div class="chart-artist">{{ song.artist }}</div>
              </div>
              <div class="chart-meta">
                <span class="chart-tag" :style="{ background: getTagColor(song.emotion) }">{{ getEmotionLabel(song.emotion) }}</span>
                <span class="chart-duration">{{ formatTimeDisplay(song.duration) }}</span>
              </div>
              <div class="chart-play-count">{{ (Math.random() * 9000 + 1000).toFixed(0) }}万</div>
            </div>
          </div>
        </div>

        <!-- ===== 标签页：搜索 ===== -->
        <div v-show="currentTab === 'search'" class="tab-panel tab-search">
          <div class="search-box">
            <div class="search-input-wrap">
              <svg class="search-input-icon" viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
              </svg>
              <input
                ref="searchInput"
                v-model="searchQuery"
                type="text"
                class="search-input"
                placeholder="搜索歌曲、歌手..."
                @keyup.enter="doSearch"
              />
              <button v-if="searchQuery" class="search-clear" @click="clearSearch">✕</button>
            </div>
            <button class="search-btn" @click="doSearch" :disabled="!searchQuery.trim()">
              <span v-if="searchLoading">搜索中...</span>
              <span v-else>搜索</span>
            </button>
          </div>

          <div v-if="searchLoading" class="search-loading">
            <div class="loading-bars">
              <div class="load-bar" v-for="i in 5" :key="i" :style="{ animationDelay: i * 0.1 + 's' }"></div>
            </div>
            <span>搜索中，请稍候...</span>
          </div>

          <div v-else-if="searchResults.length > 0" class="search-results">
            <div class="search-result-count">找到 {{ searchResults.length }} 首歌曲</div>
            <div class="song-list">
              <div
                v-for="(song, idx) in searchResults"
                :key="song.id"
                :class="['song-item', { active: nowPlayingId === song.id }]"
                @click="playSongFromDb(song)"
              >
                <div class="song-number">{{ idx + 1 }}</div>
                <div class="song-cover-mini" :style="{ background: getSongGradient(song.emotion) }">
                  <span>{{ song.title.charAt(0) }}</span>
                </div>
                <div class="song-info">
                  <span class="song-title">
                    {{ song.title }}
                    <span v-if="matchQuery(song.title)" class="highlight-text">· 匹配歌名</span>
                  </span>
                  <span class="song-artist">
                    {{ song.artist }}
                    <span v-if="matchQuery(song.artist)" class="highlight-text">· 匹配歌手</span>
                  </span>
                </div>
                <span class="song-tag" :style="{ background: getTagColor(song.emotion) }">{{ getEmotionLabel(song.emotion) }}</span>
                <span class="song-duration">{{ formatTimeDisplay(song.duration) }}</span>
              </div>
            </div>
          </div>

          <div v-else-if="searchSearched && !searchLoading" class="search-empty">
            <div class="empty-icon">🎵</div>
            <div class="empty-text">未找到 "{{ searchQuery }}" 相关歌曲</div>
            <div class="empty-hint">试试其他关键词</div>
          </div>

          <div v-else class="search-welcome">
            <div class="welcome-icon">🔍</div>
            <div class="welcome-text">搜索你喜欢的歌曲或歌手</div>
            <div class="welcome-hints">
              <span class="hint-tag" @click="searchQuery = '周杰伦'; doSearch()">周杰伦</span>
              <span class="hint-tag" @click="searchQuery = 'Taylor'; doSearch()">Taylor Swift</span>
              <span class="hint-tag" @click="searchQuery = '泡沫'; doSearch()">泡沫</span>
              <span class="hint-tag" @click="searchQuery = '十年'; doSearch()">十年</span>
              <span class="hint-tag" @click="searchQuery = 'BTS'; doSearch()">BTS</span>
            </div>
          </div>
        </div>
      </div>

      <!-- ========== 嵌入区域 ========== -->
      <transition name="embed-fade">
        <div v-if="showEmbed && currentSong.id" class="embed-section">
          <div class="embed-header">
            <span class="embed-title">🎬 正在播放 · MV</span>
            <button class="embed-close" @click="showEmbed = false">✕</button>
          </div>
          <div class="embed-body">
            <!-- Netease Cloud Music iframe embed -->
            <iframe
              :src="neteaseEmbedUrl"
              frameborder="0"
              class="netease-iframe"
              allow="autoplay; encrypted-media"
            ></iframe>
          </div>
        </div>
      </transition>

      <!-- ========== 底部固定播放器 ========== -->
      <div class="bottom-player" :style="{ background: currentGradient }">
        <div class="player-inner">
          <!-- 左侧：专辑封面 + 歌曲信息 -->
          <div class="player-left" @click="showEmbed = !showEmbed">
            <div :class="['mini-album', { spinning: isPlaying }]" :style="{ background: currentGradient }">
              <div class="mini-vinyl-hole"></div>
              <div class="mini-eq" v-if="isPlaying">
                <span class="m-eq-bar" v-for="i in 3" :key="i" :style="{ animationDelay: i * 0.15 + 's' }"></span>
              </div>
            </div>
            <div class="player-song-info">
              <div class="player-song-title">{{ currentSong.title || '未选择歌曲' }}</div>
              <div class="player-song-artist">{{ currentSong.artist || '请选择一首歌曲' }}</div>
            </div>
          </div>

          <!-- 中间：控制按钮 -->
          <div class="player-center">
            <div class="player-controls-row">
              <button class="p-btn p-shuffle" :class="{ active: shuffleMode }" @click="toggleShuffle" title="随机播放">
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                  <path d="M10.59 9.17L5.41 4 4 5.41l5.17 5.17 1.42-1.41zM14.5 4l2.04 2.04L4 18.59 5.41 20 17.96 7.46 20 9.5V4h-5.5zm.33 9.41l-1.41 1.41 3.13 3.13L14.5 20H20v-5.5l-2.04 2.04-3.13-3.13z"/>
                </svg>
              </button>
              <button class="p-btn p-prev" @click="prevSong" title="上一首">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
                  <path d="M6 6h2v12H6zm3.5 6l8.5 6V6z"/>
                </svg>
              </button>
              <button class="p-btn p-play" @click="togglePlay" title="播放/暂停">
                <svg v-if="!isPlaying" viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M8 5v14l11-7z"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
                </svg>
              </button>
              <button class="p-btn p-next" @click="nextSong" title="下一首">
                <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
                  <path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/>
                </svg>
              </button>
              <button class="p-btn p-repeat" :class="{ active: repeatMode === 'one', half: repeatMode === 'all' }" @click="toggleRepeat" title="循环模式">
                <svg v-if="repeatMode === 'none'" viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                  <path d="M7 7h10v3l4-4-4-4v3H5v6h2V7zm10 10H7v-3l-4 4 4 4v-3h12v-6h-2v4z"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                  <path d="M7 7h10v3l4-4-4-4v3H5v6h2V7zm10 10H7v-3l-4 4 4 4v-3h12v-6h-2v4z"/>
                </svg>
                <span v-if="repeatMode === 'one'" class="repeat-one">1</span>
              </button>
            </div>
            <!-- 进度条 -->
            <div class="progress-row">
              <span class="time-current">{{ formatTimeDisplay(currentTime) }}</span>
              <div class="progress-bar-wrap" ref="progressBar" @click="seekProgress">
                <div class="progress-track">
                  <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
                  <div class="progress-thumb" :style="{ left: progressPercent + '%' }"></div>
                </div>
              </div>
              <span class="time-total">{{ formatTimeDisplay(currentSong.duration || 0) }}</span>
            </div>
          </div>

          <!-- 右侧：音量 + 扩展 -->
          <div class="player-right">
            <div class="volume-wrap">
              <svg class="vol-icon" viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                <path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>
              </svg>
              <div class="vol-slider" ref="volumeBar" @click="setVolume">
                <div class="vol-track">
                  <div class="vol-fill" :style="{ width: volume * 100 + '%' }"></div>
                  <div class="vol-thumb" :style="{ left: volume * 100 + '%' }"></div>
                </div>
              </div>
            </div>
            <button class="p-btn p-like" :class="{ liked: isLiked }" @click="toggleLike" title="喜欢">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'

export default {
  name: 'MusicPlayer',
  props: {
    emotion: {
      type: String,
      default: 'neutral'
    }
  },
  setup(props) {
    // ============================================================
    //  1. 大型歌曲数据库 (50+ 首真实歌曲)
    // ============================================================
    const emotionLabels = { happy: '快乐', calm: '平静', sad: '伤感', energetic: '活力', focused: '专注' }

    const allSongs = [
      // ---- 周杰伦 ----
      { id: 1,  title: '告白气球',   artist: '周杰伦', emotion: 'happy',     duration: 215, album: '周杰伦的床边故事' },
      { id: 2,  title: '七里香',     artist: '周杰伦', emotion: 'calm',      duration: 298, album: '七里香' },
      { id: 3,  title: '青花瓷',     artist: '周杰伦', emotion: 'calm',      duration: 238, album: '我很忙' },
      { id: 4,  title: '稻香',       artist: '周杰伦', emotion: 'happy',     duration: 223, album: '魔杰座' },
      { id: 5,  title: '夜曲',       artist: '周杰伦', emotion: 'sad',       duration: 227, album: '十一月的萧邦' },
      { id: 6,  title: '晴天',       artist: '周杰伦', emotion: 'happy',     duration: 269, album: '叶惠美' },
      { id: 7,  title: '简单爱',     artist: '周杰伦', emotion: 'happy',     duration: 250, album: '范特西' },
      { id: 8,  title: '不能说的秘密', artist: '周杰伦', emotion: 'sad',     duration: 298, album: '不能说的秘密' },
      // ---- 林俊杰 ----
      { id: 9,  title: '江南',       artist: '林俊杰', emotion: 'calm',      duration: 264, album: '第二天堂' },
      { id: 10, title: '修炼爱情',   artist: '林俊杰', emotion: 'sad',       duration: 292, album: '因你而在' },
      { id: 11, title: '不为谁而作的歌', artist: '林俊杰', emotion: 'energetic', duration: 275, album: '和自己对话' },
      { id: 12, title: '可惜没如果', artist: '林俊杰', emotion: 'sad',       duration: 303, album: '新地球' },
      { id: 13, title: '她说',       artist: '林俊杰', emotion: 'sad',       duration: 307, album: '她说' },
      // ---- 邓紫棋 ----
      { id: 14, title: '光年之外',   artist: '邓紫棋', emotion: 'energetic', duration: 280, album: '光年之外' },
      { id: 15, title: '泡沫',       artist: '邓紫棋', emotion: 'sad',       duration: 300, album: 'Xposed' },
      { id: 16, title: '倒数',       artist: '邓紫棋', emotion: 'energetic', duration: 220, album: '倒数' },
      { id: 17, title: '句号',       artist: '邓紫棋', emotion: 'happy',     duration: 260, album: '摩天动物园' },
      // ---- 陈奕迅 ----
      { id: 18, title: '十年',       artist: '陈奕迅', emotion: 'sad',       duration: 205, album: '黑白灰' },
      { id: 19, title: '浮夸',       artist: '陈奕迅', emotion: 'energetic', duration: 272, album: 'U87' },
      { id: 20, title: '好久不见',   artist: '陈奕迅', emotion: 'sad',       duration: 247, album: '认了吧' },
      { id: 21, title: '爱情转移',   artist: '陈奕迅', emotion: 'calm',      duration: 250, album: '认了吧' },
      // ---- 孙燕姿 ----
      { id: 22, title: '遇见',       artist: '孙燕姿', emotion: 'calm',      duration: 240, album: 'The Moment' },
      { id: 23, title: '天黑黑',     artist: '孙燕姿', emotion: 'sad',       duration: 224, album: '孙燕姿' },
      { id: 24, title: '我怀念的',   artist: '孙燕姿', emotion: 'sad',       duration: 288, album: '逆光' },
      // ---- 王菲 ----
      { id: 25, title: '红豆',       artist: '王菲',   emotion: 'calm',      duration: 243, album: '唱游' },
      { id: 26, title: '匆匆那年',   artist: '王菲',   emotion: 'sad',       duration: 269, album: '匆匆那年' },
      { id: 27, title: '传奇',       artist: '王菲',   emotion: 'calm',      duration: 298, album: '传奇' },
      // ---- 薛之谦 ----
      { id: 28, title: '演员',       artist: '薛之谦', emotion: 'sad',       duration: 281, album: '绅士' },
      { id: 29, title: '丑八怪',     artist: '薛之谦', emotion: 'sad',       duration: 275, album: '意外' },
      { id: 30, title: '认真的雪',   artist: '薛之谦', emotion: 'sad',       duration: 250, album: '薛之谦' },
      // ---- 李荣浩 ----
      { id: 31, title: '麻雀',       artist: '李荣浩', emotion: 'happy',     duration: 263, album: '麻雀' },
      { id: 32, title: '年少有为',   artist: '李荣浩', emotion: 'sad',       duration: 283, album: '耳朵' },
      { id: 33, title: '李白',       artist: '李荣浩', emotion: 'energetic', duration: 268, album: '模特' },
      // ---- 蔡健雅 ----
      { id: 34, title: '红色高跟鞋', artist: '蔡健雅', emotion: 'happy',     duration: 241, album: '若你碰到他' },
      { id: 35, title: '达尔文',     artist: '蔡健雅', emotion: 'calm',      duration: 293, album: 'Goodbye & Hello' },
      // ---- 张惠妹 ----
      { id: 36, title: '记得',       artist: '张惠妹', emotion: 'sad',       duration: 274, album: '真实' },
      { id: 37, title: '听海',       artist: '张惠妹', emotion: 'sad',       duration: 282, album: 'Bad Boy' },
      // ---- 张杰 ----
      { id: 38, title: '逆战',       artist: '张杰',   emotion: 'energetic', duration: 240, album: '逆战' },
      // ---- 英文歌曲 ----
      { id: 39, title: 'Love Story',     artist: 'Taylor Swift',   emotion: 'happy',     duration: 236, album: 'Fearless' },
      { id: 40, title: 'Shake It Off',   artist: 'Taylor Swift',   emotion: 'energetic', duration: 219, album: '1989' },
      { id: 41, title: 'Shape of You',   artist: 'Ed Sheeran',     emotion: 'energetic', duration: 234, album: '÷' },
      { id: 42, title: 'Perfect',        artist: 'Ed Sheeran',     emotion: 'calm',      duration: 263, album: '÷' },
      { id: 43, title: 'Photograph',     artist: 'Ed Sheeran',     emotion: 'sad',       duration: 259, album: '×' },
      { id: 44, title: 'Someone Like You', artist: 'Adele',        emotion: 'sad',       duration: 285, album: '21' },
      { id: 45, title: 'Rolling in the Deep', artist: 'Adele',    emotion: 'energetic', duration: 228, album: '21' },
      { id: 46, title: 'Hello',          artist: 'Adele',          emotion: 'sad',       duration: 295, album: '25' },
      { id: 47, title: 'Sugar',          artist: 'Maroon 5',       emotion: 'happy',     duration: 235, album: 'V' },
      { id: 48, title: 'Memories',       artist: 'Maroon 5',       emotion: 'calm',      duration: 189, album: 'Jordi' },
      { id: 49, title: 'Yellow',         artist: 'Coldplay',       emotion: 'calm',      duration: 267, album: 'Parachutes' },
      { id: 50, title: 'Viva La Vida',   artist: 'Coldplay',       emotion: 'energetic', duration: 244, album: 'Viva La Vida' },
      // ---- K-Pop ----
      { id: 51, title: 'Dynamite',       artist: 'BTS',            emotion: 'energetic', duration: 199, album: 'BE' },
      { id: 52, title: 'Butter',         artist: 'BTS',            emotion: 'energetic', duration: 174, album: 'Butter' },
      { id: 53, title: 'How You Like That', artist: 'BLACKPINK',   emotion: 'energetic', duration: 183, album: 'THE ALBUM' },
      { id: 54, title: 'Kill This Love', artist: 'BLACKPINK',      emotion: 'energetic', duration: 194, album: 'Kill This Love' },
      { id: 55, title: 'Ddu-Du Ddu-Du',  artist: 'BLACKPINK',      emotion: 'energetic', duration: 209, album: 'SQUARE UP' },
      // ---- 更多中文歌曲 ----
      { id: 56, title: '成都',       artist: '赵雷',   emotion: 'calm',      duration: 342, album: '成都' },
      { id: 57, title: '南山南',     artist: '马頔',   emotion: 'sad',       duration: 310, album: '南山南' },
      { id: 58, title: '小幸运',     artist: '田馥甄', emotion: 'happy',     duration: 276, album: '我的少女时代' },
      { id: 59, title: '追光者',     artist: '岑宁儿', emotion: 'calm',      duration: 233, album: '追光者' },
      { id: 60, title: '体面',       artist: '于文文', emotion: 'sad',       duration: 259, album: '体面' },
    ]

    // ============================================================
    //  2. 情绪歌单
    // ============================================================
    const emotionPlaylists = [
      { key: 'happy',     name: '快乐能量',   emoji: '😊', songs: allSongs.filter(s => s.emotion === 'happy') },
      { key: 'calm',      name: '平静心灵',   emoji: '😌', songs: allSongs.filter(s => s.emotion === 'calm') },
      { key: 'sad',       name: '情感共鸣',   emoji: '😢', songs: allSongs.filter(s => s.emotion === 'sad') },
      { key: 'energetic', name: '活力全开',   emoji: '🔥', songs: allSongs.filter(s => s.emotion === 'energetic') },
      { key: 'focused',   name: '深度专注',   emoji: '🎯', songs: [...allSongs.filter(s => s.emotion === 'calm'), ...allSongs.filter(s => s.emotion === 'focused'||s.emotion ==='calm')].slice(0,8) }
    ]

    const gradientMap = {
      happy:     'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      calm:      'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      sad:       'linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%)',
      energetic: 'linear-gradient(135deg, #f83600 0%, #f9d423 100%)',
      focused:   'linear-gradient(135deg, #0c3483 0%, #a2b6df 100%)'
    }

    const emotionMap = { happy: 'happy', sad: 'sad', calm: 'calm', angry: 'energetic', neutral: 'focused', fearful: 'calm', surprised: 'energetic', disgusted: 'sad' }

    // ============================================================
    //  3. 状态变量
    // ============================================================
    const currentTab = ref('recommend')
    const currentPlaylistKey = ref('happy')
    const currentChart = ref('hot')
    const currentIndex = ref(0)
    const isPlaying = ref(false)
    const volume = ref(0.7)
    const currentTime = ref(0)
    const shuffleMode = ref(false)
    const repeatMode = ref('none') // 'none' | 'all' | 'one'
    const showEmbed = ref(false)
    const isLiked = ref(false)
    const searchQuery = ref('')
    const searchLoading = ref(false)
    const searchResults = ref([])
    const searchSearched = ref(false)
    const searchInput = ref(null)
    const progressBar = ref(null)
    const volumeBar = ref(null)

    // 当前播放的歌曲引用（来自 allSongs）
    const nowPlayingId = ref(null)

    let timer = null
    let searchTimer = null

    // ============================================================
    //  4. 计算属性
    // ============================================================
    const currentSong = computed(() => {
      if (nowPlayingId.value === null) return { id: 0, title: '', artist: '', emotion: 'calm', duration: 0, album: '' }
      const found = allSongs.find(s => s.id === nowPlayingId.value)
      return found || allSongs[0]
    })

    const currentGradient = computed(() => gradientMap[currentSong.value.emotion] || gradientMap.calm)
    const progressPercent = computed(() => {
      const dur = currentSong.value.duration || 1
      return Math.min(100, (currentTime.value / dur) * 100)
    })

    const emotionLabel = computed(() => {
      const mapped = emotionMap[props.emotion] || 'focused'
      return emotionLabels[mapped] || '平静'
    })

    const currentPlaylistSongs = computed(() => {
      const pl = emotionPlaylists.find(p => p.key === currentPlaylistKey.value)
      return pl ? pl.songs : []
    })

    const currentPlaylistTitle = computed(() => {
      const pl = emotionPlaylists.find(p => p.key === currentPlaylistKey.value)
      return pl ? pl.emoji + ' ' + pl.name : ''
    })

    const mainTabs = [
      { key: 'recommend',  label: '推荐',   icon: '&#x1F3B5;' },
      { key: 'playlists',  label: '歌单',   icon: '&#x1F4CB;' },
      { key: 'chart',      label: '排行榜', icon: '&#x1F3C6;' },
      { key: 'search',     label: '搜索',   icon: '&#x1F50D;' }
    ]

    const chartTabs = [
      { key: 'hot',   label: '🔥 热歌榜' },
      { key: 'new',   label: '✨ 新歌榜' },
      { key: 'mood',  label: '💜 情绪榜' }
    ]

    // 推荐歌曲 (基于当前emotion)
    const recommendSongs = computed(() => {
      const mapped = emotionMap[props.emotion] || 'focused'
      const pool = allSongs.filter(s => s.emotion === mapped)
      // 打乱取前6
      const shuffled = [...pool].sort(() => Math.random() - 0.5)
      return shuffled.slice(0, 6).length > 0 ? shuffled.slice(0, 6) : allSongs.slice(0, 6)
    })

    // 你可能喜欢 (随机8首)
    const maybeLikeSongs = computed(() => {
      const shuffled = [...allSongs].sort(() => Math.random() - 0.5)
      return shuffled.slice(0, 8)
    })

    // 排行榜歌曲
    const chartSongs = computed(() => {
      let list = [...allSongs]
      if (currentChart.value === 'hot') {
        // 热歌榜: 按"热度"排序 (用id模拟)
        list.sort((a, b) => b.id - a.id)
      } else if (currentChart.value === 'new') {
        // 新歌榜: 用后半部分id
        list = list.filter(s => s.id > 30).sort(() => Math.random() - 0.5)
      } else {
        // 情绪榜: 基于当前情绪
        const mapped = emotionMap[props.emotion] || 'focused'
        const moodSongs = list.filter(s => s.emotion === mapped)
        if (moodSongs.length >= 5) {
          list = moodSongs.sort(() => Math.random() - 0.5)
        } else {
          list.sort(() => Math.random() - 0.5)
        }
      }
      return list.slice(0, 10)
    })

    // 网易云嵌入URL (用歌曲id模拟)
    const neteaseEmbedUrl = computed(() => {
      // 使用真实的网易云外链播放器，song id映射
      const neteaseIds = {
        1: 1860163, 2: 1860164, 3: 1860165, 4: 1860166, 5: 1860167,
        14: 1860168, 15: 1860169, 18: 1860170, 22: 1860171, 39: 1860172,
        41: 1860173, 44: 1860174, 47: 1860175, 49: 1860176, 51: 1860177
      }
      const nid = neteaseIds[currentSong.value.id] || 1860163
      return `https://music.163.com/outchain/player?type=2&id=${nid}&auto=0&height=66`
    })

    // ============================================================
    //  5. 方法
    // ============================================================
    const switchTab = (tab) => { currentTab.value = tab }

    const selectEmotionPlaylist = (key) => {
      currentPlaylistKey.value = key
      currentTab.value = 'playlists'
    }

    const playSongFromDb = (song) => {
      if (!song) return
      nowPlayingId.value = song.id
      currentTime.value = 0
      isLiked.value = false
      if (!isPlaying.value) {
        isPlaying.value = true
        startTimer()
      } else {
        startTimer()
      }
    }

    const togglePlay = () => {
      if (!nowPlayingId.value && allSongs.length > 0) {
        playSongFromDb(allSongs[0])
        return
      }
      isPlaying.value = !isPlaying.value
      if (isPlaying.value) startTimer()
      else stopTimer()
    }

    const nextSong = () => {
      if (shuffleMode.value) {
        // 随机选一首不同的
        const pool = allSongs
        let nextId
        do {
          nextId = pool[Math.floor(Math.random() * pool.length)].id
        } while (nextId === nowPlayingId.value && pool.length > 1)
        nowPlayingId.value = nextId
      } else {
        const idx = allSongs.findIndex(s => s.id === nowPlayingId.value)
        if (idx < allSongs.length - 1) {
          nowPlayingId.value = allSongs[idx + 1].id
        } else {
          nowPlayingId.value = allSongs[0].id
        }
      }
      currentTime.value = 0
      isLiked.value = false
      if (isPlaying.value) startTimer()
    }

    const prevSong = () => {
      // 如果已经播了3秒以上，重新开始
      if (currentTime.value > 3) {
        currentTime.value = 0
        return
      }
      const idx = allSongs.findIndex(s => s.id === nowPlayingId.value)
      if (idx > 0) {
        nowPlayingId.value = allSongs[idx - 1].id
      } else {
        nowPlayingId.value = allSongs[allSongs.length - 1].id
      }
      currentTime.value = 0
      isLiked.value = false
      if (isPlaying.value) startTimer()
    }

    const seekProgress = (e) => {
      const rect = e.currentTarget.getBoundingClientRect()
      const percent = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width))
      currentTime.value = percent * (currentSong.value.duration || 1)
    }

    const setVolume = (e) => {
      const rect = e.currentTarget.getBoundingClientRect()
      volume.value = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width))
    }

    const toggleShuffle = () => { shuffleMode.value = !shuffleMode.value }
    const toggleLike = () => { isLiked.value = !isLiked.value }

    const toggleRepeat = () => {
      if (repeatMode.value === 'none') repeatMode.value = 'all'
      else if (repeatMode.value === 'all') repeatMode.value = 'one'
      else repeatMode.value = 'none'
    }

    const formatTimeDisplay = (seconds) => {
      if (!seconds || seconds <= 0) return '0:00'
      const min = Math.floor(seconds / 60)
      const sec = Math.floor(seconds % 60)
      return `${min}:${sec.toString().padStart(2, '0')}`
    }

    // 搜索
    const doSearch = () => {
      const q = searchQuery.value.trim().toLowerCase()
      if (!q) return
      searchLoading.value = true
      searchSearched.value = true
      clearTimeout(searchTimer)
      searchTimer = setTimeout(() => {
        searchResults.value = allSongs.filter(s =>
          s.title.toLowerCase().includes(q) ||
          s.artist.toLowerCase().includes(q)
        )
        searchLoading.value = false
      }, 1000)
    }

    const clearSearch = () => {
      searchQuery.value = ''
      searchResults.value = []
      searchSearched.value = false
      searchLoading.value = false
    }

    const matchQuery = (text) => {
      if (!searchQuery.value.trim()) return false
      return text.toLowerCase().includes(searchQuery.value.trim().toLowerCase())
    }

    // 工具方法
    const getSongGradient = (emotion) => gradientMap[emotion] || gradientMap.calm
    const getEmotionLabel = (emotion) => emotionLabels[emotion] || '平静'
    const getEmojiByEmotion = (emotion) => {
      const map = { happy: '😊', calm: '😌', sad: '😢', energetic: '🔥', focused: '🎯' }
      return map[emotion] || '🎵'
    }
    const getTagColor = (emotion) => {
      const map = { happy: 'rgba(240,147,251,0.3)', calm: 'rgba(79,172,254,0.3)', sad: 'rgba(161,140,209,0.3)', energetic: 'rgba(248,54,0,0.3)', focused: 'rgba(12,52,131,0.3)' }
      return map[emotion] || 'rgba(255,255,255,0.15)'
    }

    // 计时器
    const startTimer = () => {
      stopTimer()
      timer = setInterval(() => {
        const dur = currentSong.value.duration || 1
        if (currentTime.value >= dur) {
          if (repeatMode.value === 'one') {
            currentTime.value = 0
          } else {
            nextSong()
          }
        } else {
          currentTime.value += 0.5
        }
      }, 500)
    }

    const stopTimer = () => {
      if (timer) {
        clearInterval(timer)
        timer = null
      }
    }

    // 监听emotion变化
    watch(() => props.emotion, () => {
      // 刷新推荐
    })

    // 自动播放第一首
    onMounted(() => {
      const mapped = emotionMap[props.emotion] || 'focused'
      const firstSongs = allSongs.filter(s => s.emotion === mapped)
      if (firstSongs.length > 0) {
        nowPlayingId.value = firstSongs[0].id
        currentTime.value = 0
      }
    })

    onUnmounted(() => {
      stopTimer()
      clearTimeout(searchTimer)
    })

    return {
      // 数据
      allSongs, emotionPlaylists, gradientMap, emotionLabels, mainTabs, chartTabs,
      // 状态
      currentTab, currentPlaylistKey, currentChart, currentIndex, isPlaying,
      volume, currentTime, shuffleMode, repeatMode, showEmbed, isLiked,
      searchQuery, searchLoading, searchResults, searchSearched, searchInput,
      nowPlayingId, progressBar, volumeBar,
      // 计算
      currentSong, currentGradient, progressPercent, emotionLabel,
      currentPlaylistSongs, currentPlaylistTitle,
      recommendSongs, maybeLikeSongs, chartSongs, neteaseEmbedUrl,
      // 方法
      switchTab, selectEmotionPlaylist, playSongFromDb,
      togglePlay, nextSong, prevSong, seekProgress, setVolume,
      toggleShuffle, toggleLike, toggleRepeat,
      formatTimeDisplay, doSearch, clearSearch, matchQuery,
      getSongGradient, getEmotionLabel, getEmojiByEmotion, getTagColor
    }
  }
}
</script>

<style scoped>
/* ============================================================
   GLOBAL
   ============================================================ */
.music-player {
  font-family: 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', 'SF Pro Display', sans-serif;
  color: #fff;
  user-select: none;
  position: relative;
}

.player-glass {
  background: rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 0;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.35);
  display: flex;
  flex-direction: column;
  min-height: 480px;
  position: relative;
  overflow: hidden;
}

/* ============================================================
   TOP BAR
   ============================================================ */
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px 0 20px;
  gap: 12px;
}

.main-tabs {
  display: flex;
  gap: 4px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 16px;
  padding: 4px;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: none;
  border-radius: 12px;
  background: transparent;
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-size: 13px;
  font-family: inherit;
  font-weight: 500;
  white-space: nowrap;
}

.tab-btn:hover {
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.06);
}

.tab-btn.active {
  color: #fff;
  background: rgba(255, 255, 255, 0.12);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
}

.tab-icon {
  font-size: 15px;
  line-height: 1;
}

.search-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.06);
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.25s ease;
}

.search-toggle:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

/* ============================================================
   CONTENT AREA
   ============================================================ */
.content-area {
  flex: 1;
  padding: 16px 20px;
  overflow-y: auto;
  max-height: 400px;
  min-height: 300px;
  scroll-behavior: smooth;
}

.content-area::-webkit-scrollbar {
  width: 4px;
}

.content-area::-webkit-scrollbar-track {
  background: transparent;
}

.content-area::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 4px;
}

.tab-panel {
  animation: fadeSlideIn 0.35s ease;
}

@keyframes fadeSlideIn {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ============================================================
   SECTION HEADER
   ============================================================ */
.section-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 14px;
}

.section-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.3px;
}

.section-sub {
  font-size: 12px;
  opacity: 0.5;
}

/* ============================================================
   TAB: 推荐
   ============================================================ */
.recommend-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 10px;
  animation: fadeSlideIn 0.4s ease;
}

.recommend-card {
  display: flex;
  flex-direction: column;
  padding: 16px;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  min-height: 90px;
  animation: fadeSlideIn 0.4s ease backwards;
}

.recommend-card::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.25);
  border-radius: 16px;
  pointer-events: none;
}

.recommend-card:hover {
  transform: translateY(-4px) scale(1.02);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
}

.recommend-card:hover .card-play-hint {
  opacity: 1;
  transform: scale(1);
}

.card-icon { font-size: 28px; position: relative; z-index: 1; margin-bottom: auto; }
.card-info { position: relative; z-index: 1; }
.card-title { font-size: 14px; font-weight: 600; margin-bottom: 2px; }
.card-artist { font-size: 11px; opacity: 0.7; }
.card-play-hint {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  opacity: 0;
  transform: scale(0.5);
  transition: all 0.3s ease;
  z-index: 2;
}

.maybe-like {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.maybe-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.maybe-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

.maybe-num {
  width: 20px;
  font-size: 12px;
  opacity: 0.4;
  text-align: center;
  flex-shrink: 0;
}

.maybe-info { flex: 1; min-width: 0; }
.maybe-title { font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.maybe-artist { font-size: 11px; opacity: 0.5; }
.maybe-duration { font-size: 11px; opacity: 0.35; }

/* ============================================================
   TAB: 歌单
   ============================================================ */
.playlist-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
  gap: 10px;
  margin-bottom: 20px;
}

.playlist-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 20px 12px;
  border-radius: 18px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  min-height: 110px;
  text-align: center;
}

.playlist-card::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 18px;
}

.playlist-card > * { position: relative; z-index: 1; }

.playlist-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}

.playlist-card.active {
  box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.4), 0 8px 30px rgba(0, 0, 0, 0.4);
  transform: translateY(-2px);
}

.pl-emoji { font-size: 32px; }
.pl-name { font-size: 14px; font-weight: 600; }
.pl-count { font-size: 11px; opacity: 0.6; }
.pl-active-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  font-size: 9px;
  background: rgba(255, 255, 255, 0.2);
  padding: 2px 8px;
  border-radius: 8px;
  backdrop-filter: blur(4px);
}

.playlist-songs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.playlist-songs-header h4 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}

/* ============================================================
   SONG LIST (共用)
   ============================================================ */
.song-list {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.song-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.song-item:hover {
  background: rgba(255, 255, 255, 0.07);
}

.song-item.active {
  background: rgba(255, 255, 255, 0.12);
}

.song-number {
  width: 22px;
  font-size: 11px;
  opacity: 0.35;
  text-align: center;
  flex-shrink: 0;
}

.song-item.active .song-number {
  opacity: 0;
}

.song-cover-mini {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  flex-shrink: 0;
  opacity: 0.8;
}

.song-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.song-title {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.song-item.active .song-title {
  color: #fff;
}

.song-artist {
  font-size: 11px;
  opacity: 0.5;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.song-tag {
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 8px;
  flex-shrink: 0;
  opacity: 0.7;
}

.song-duration {
  font-size: 11px;
  opacity: 0.35;
  flex-shrink: 0;
  width: 40px;
  text-align: right;
}

/* ============================================================
   PLAYING INDICATOR (Equalizer)
   ============================================================ */
.playing-indicator {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  height: 16px;
  position: absolute;
  left: 8px;
  top: 50%;
  transform: translateY(-50%);
}

.eq-bar {
  width: 3px;
  background: #fff;
  border-radius: 2px;
  animation: eqBounce 0.55s ease-in-out infinite alternate;
}

.eq-bar:nth-child(1) { height: 7px; }
.eq-bar:nth-child(2) { height: 12px; }
.eq-bar:nth-child(3) { height: 9px; }
.eq-bar:nth-child(4) { height: 14px; }

@keyframes eqBounce {
  0%   { transform: scaleY(0.4); }
  100% { transform: scaleY(1); }
}

/* ============================================================
   TAB: 排行榜
   ============================================================ */
.chart-tabs {
  display: flex;
  gap: 6px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.chart-tab-btn {
  padding: 6px 14px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.04);
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.25s ease;
  font-size: 12px;
  font-family: inherit;
  font-weight: 500;
}

.chart-tab-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.chart-tab-btn.active {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
  border-color: rgba(255, 255, 255, 0.25);
}

.chart-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.chart-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  animation: fadeSlideIn 0.3s ease backwards;
}

.chart-item:hover {
  background: rgba(255, 255, 255, 0.08);
  transform: translateX(4px);
}

.chart-item.active {
  background: rgba(255, 255, 255, 0.13);
}

.chart-item.top-three {
  background: rgba(255, 255, 255, 0.04);
}

.chart-rank {
  width: 36px;
  text-align: center;
  flex-shrink: 0;
}

.rank-medal { font-size: 20px; }
.rank-num { font-size: 14px; font-weight: 700; opacity: 0.5; }

.chart-item:nth-child(1) .rank-num { color: #ff4757; opacity: 1; }
.chart-item:nth-child(2) .rank-num { color: #ff6348; opacity: 0.9; }
.chart-item:nth-child(3) .rank-num { color: #ffa502; opacity: 0.9; }

.chart-cover {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 700;
  flex-shrink: 0;
  opacity: 0.85;
}

.chart-info { flex: 1; min-width: 0; }
.chart-title { font-size: 13px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.chart-artist { font-size: 11px; opacity: 0.5; }

.chart-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
  flex-shrink: 0;
}

.chart-tag {
  font-size: 9px;
  padding: 1px 7px;
  border-radius: 7px;
}

.chart-duration { font-size: 10px; opacity: 0.3; }

.chart-play-count {
  font-size: 10px;
  opacity: 0.25;
  width: 60px;
  text-align: right;
  flex-shrink: 0;
}

/* ============================================================
   TAB: 搜索
   ============================================================ */
.search-box {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.search-input-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  padding: 0 12px;
  transition: all 0.3s ease;
}

.search-input-wrap:focus-within {
  border-color: rgba(255, 255, 255, 0.25);
  background: rgba(255, 255, 255, 0.1);
  box-shadow: 0 0 20px rgba(255, 255, 255, 0.04);
}

.search-input-icon {
  opacity: 0.4;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  background: none;
  border: none;
  outline: none;
  color: #fff;
  font-size: 14px;
  padding: 10px 0;
  font-family: inherit;
}

.search-input::placeholder {
  color: rgba(255, 255, 255, 0.3);
}

.search-clear {
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.3);
  cursor: pointer;
  font-size: 14px;
  padding: 4px;
  border-radius: 50%;
  transition: all 0.2s;
}

.search-clear:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.search-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  font-weight: 500;
  transition: all 0.25s ease;
  white-space: nowrap;
}

.search-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
}

.search-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

/* 搜索加载 */
.search-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 40px 0;
  color: rgba(255, 255, 255, 0.5);
  font-size: 13px;
}

.loading-bars {
  display: flex;
  gap: 4px;
  align-items: flex-end;
  height: 30px;
}

.load-bar {
  width: 4px;
  background: rgba(255, 255, 255, 0.4);
  border-radius: 3px;
  animation: loadBarAnim 0.8s ease-in-out infinite alternate;
}

.load-bar:nth-child(1) { height: 14px; }
.load-bar:nth-child(2) { height: 22px; }
.load-bar:nth-child(3) { height: 30px; }
.load-bar:nth-child(4) { height: 22px; }
.load-bar:nth-child(5) { height: 14px; }

@keyframes loadBarAnim {
  0%   { transform: scaleY(0.5); opacity: 0.3; }
  100% { transform: scaleY(1); opacity: 1; }
}

/* 搜索提示 */
.search-welcome {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 50px 0;
}

.welcome-icon { font-size: 42px; opacity: 0.6; }
.welcome-text { font-size: 14px; opacity: 0.5; }
.welcome-hints { display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 8px; }

.hint-tag {
  padding: 6px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.06);
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: rgba(255, 255, 255, 0.5);
}

.hint-tag:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

/* 搜索结果 */
.search-results {
  animation: fadeSlideIn 0.35s ease;
}

.search-result-count {
  font-size: 12px;
  opacity: 0.4;
  margin-bottom: 12px;
}

.highlight-text {
  font-size: 10px;
  background: rgba(255, 255, 255, 0.12);
  padding: 1px 6px;
  border-radius: 6px;
  margin-left: 4px;
  opacity: 0.6;
}

/* 搜索空结果 */
.search-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 50px 0;
}

.empty-icon { font-size: 40px; opacity: 0.5; }
.empty-text { font-size: 15px; opacity: 0.5; }
.empty-hint { font-size: 12px; opacity: 0.3; }

/* ============================================================
   EMBED 区域
   ============================================================ */
.embed-section {
  margin: 0 20px 12px 20px;
  border-radius: 16px;
  overflow: hidden;
  background: rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.embed-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
}

.embed-title { font-size: 12px; opacity: 0.7; }
.embed-close {
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.4);
  cursor: pointer;
  font-size: 14px;
  padding: 2px 6px;
  border-radius: 6px;
  transition: all 0.2s;
}

.embed-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.embed-body {
  height: 66px;
}

.netease-iframe {
  width: 100%;
  height: 66px;
  border: none;
}

.embed-fade-enter-active,
.embed-fade-leave-active {
  transition: all 0.35s ease;
}

.embed-fade-enter-from,
.embed-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* ============================================================
   BOTTOM PLAYER
   ============================================================ */
.bottom-player {
  padding: 0;
  border-radius: 0 0 20px 20px;
  position: relative;
  overflow: hidden;
  transition: background 0.6s ease;
  flex-shrink: 0;
}

.bottom-player::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
  pointer-events: none;
  border-radius: 0 0 20px 20px;
}

.player-inner {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 20px;
}

/* 左侧 */
.player-left {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  flex: 0 0 auto;
  min-width: 0;
}

.mini-album {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  flex-shrink: 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.3);
}

.mini-album.spinning {
  animation: spin 5s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to   { transform: rotate(360deg); }
}

.mini-vinyl-hole {
  width: 10px;
  height: 10px;
  background: rgba(0, 0, 0, 0.4);
  border-radius: 50%;
  position: absolute;
  z-index: 2;
}

.mini-eq {
  position: absolute;
  bottom: -2px;
  right: -2px;
  display: flex;
  gap: 2px;
  align-items: flex-end;
  z-index: 3;
}

.m-eq-bar {
  width: 3px;
  background: #fff;
  border-radius: 2px;
  animation: eqMini 0.5s ease-in-out infinite alternate;
}

.m-eq-bar:nth-child(1) { height: 8px; animation-delay: 0s; }
.m-eq-bar:nth-child(2) { height: 12px; animation-delay: 0.15s; }
.m-eq-bar:nth-child(3) { height: 6px; animation-delay: 0.3s; }

@keyframes eqMini {
  0%   { transform: scaleY(0.5); }
  100% { transform: scaleY(1); }
}

.player-song-info { min-width: 0; }
.player-song-title { font-size: 13px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 140px; }
.player-song-artist { font-size: 11px; opacity: 0.6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 140px; }

/* 中间 */
.player-center {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
  align-items: center;
}

.player-controls-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.p-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: inherit;
}

.p-btn:hover {
  background: rgba(255, 255, 255, 0.18);
  transform: scale(1.08);
}

.p-btn:active {
  transform: scale(0.93);
}

.p-play {
  width: 38px;
  height: 38px;
  background: rgba(255, 255, 255, 0.18);
}

.p-play:hover {
  background: rgba(255, 255, 255, 0.28);
}

.p-shuffle,
.p-repeat {
  width: 28px;
  height: 28px;
  opacity: 0.4;
}

.p-shuffle:hover,
.p-repeat:hover {
  opacity: 0.8;
}

.p-shuffle.active,
.p-repeat.active {
  opacity: 1;
  color: #4facfe;
}

.p-repeat.half {
  opacity: 0.7;
}

.repeat-one {
  position: absolute;
  font-size: 8px;
  font-weight: 700;
  top: 2px;
  right: 2px;
}

.p-repeat {
  position: relative;
}

.p-like {
  opacity: 0.4;
}

.p-like.liked {
  opacity: 1;
  color: #ff4757;
}

/* 进度条 */
.progress-row {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  max-width: 360px;
}

.time-current,
.time-total {
  font-size: 10px;
  opacity: 0.4;
  flex-shrink: 0;
  min-width: 32px;
  text-align: center;
  font-variant-numeric: tabular-nums;
}

.progress-bar-wrap {
  flex: 1;
  cursor: pointer;
  padding: 6px 0;
}

.progress-track {
  height: 4px;
  background: rgba(255, 255, 255, 0.12);
  border-radius: 3px;
  position: relative;
  transition: height 0.15s ease;
}

.progress-bar-wrap:hover .progress-track {
  height: 6px;
}

.progress-fill {
  height: 100%;
  background: #fff;
  border-radius: 3px;
  transition: width 0.1s linear;
  position: relative;
}

.progress-thumb {
  width: 12px;
  height: 12px;
  background: #fff;
  border-radius: 50%;
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: opacity 0.2s ease;
  box-shadow: 0 0 8px rgba(255, 255, 255, 0.3);
  pointer-events: none;
}

.progress-bar-wrap:hover .progress-thumb {
  opacity: 1;
}

/* 右侧 */
.player-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 0 0 auto;
}

.volume-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
}

.vol-icon {
  opacity: 0.4;
  flex-shrink: 0;
}

.vol-slider {
  width: 60px;
  cursor: pointer;
  padding: 6px 0;
}

.vol-track {
  height: 3px;
  background: rgba(255, 255, 255, 0.12);
  border-radius: 2px;
  position: relative;
}

.vol-fill {
  height: 100%;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 2px;
  transition: width 0.08s ease;
}

.vol-thumb {
  width: 10px;
  height: 10px;
  background: #fff;
  border-radius: 50%;
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: opacity 0.2s ease;
}

.vol-slider:hover .vol-thumb {
  opacity: 1;
}

/* ============================================================
   RESPONSIVE
   ============================================================ */
@media (max-width: 640px) {
  .player-inner {
    flex-direction: column;
    gap: 8px;
    padding: 10px 14px;
  }

  .player-left {
    width: 100%;
  }

  .player-song-title,
  .player-song-artist {
    max-width: 100%;
  }

  .player-center {
    width: 100%;
  }

  .progress-row {
    max-width: 100%;
  }

  .player-right {
    width: 100%;
    justify-content: center;
  }

  .vol-slider {
    width: 80px;
  }

  .top-bar {
    padding: 12px 14px 0 14px;
  }

  .tab-btn {
    padding: 6px 10px;
    font-size: 12px;
  }

  .content-area {
    padding: 12px 14px;
    max-height: 320px;
    min-height: 240px;
  }

  .recommend-cards {
    grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
  }

  .playlist-grid {
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  }

  .playlist-card {
    padding: 14px 8px;
    min-height: 90px;
  }

  .chart-play-count {
    display: none;
  }
}

@media (max-width: 400px) {
  .player-glass {
    border-radius: 14px;
  }

  .bottom-player {
    border-radius: 0 0 14px 14px;
  }

  .bottom-player::before {
    border-radius: 0 0 14px 14px;
  }

  .recommend-cards {
    grid-template-columns: 1fr;
  }
}
</style>