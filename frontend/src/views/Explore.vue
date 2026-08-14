<template>
  <div class="explore-layout">
    <Sidebar />
    <div class="page-container">
      <Navbar />
      <div class="page-content">
        <EmotionParticles :emotion="emotionStore.currentEmotion" :density="40" />

        <!-- Hero Banner -->
        <div class="hero-banner">
          <div class="hero-bg-gradient"></div>
          <div class="hero-bg-pattern"></div>
          <div class="hero-content">
            <div class="hero-text">
              <h1 class="hero-title">🔍 探索发现</h1>
              <p class="hero-subtitle">情绪资讯 · 心理知识 · 时事新闻 · 自我成长 —— 每一天，都在成为更好的自己</p>
            </div>
            <div class="stats-row">
              <div class="stat-card" v-for="stat in stats" :key="stat.label">
                <div class="stat-icon">{{ stat.icon }}</div>
                <div class="stat-info">
                  <span class="stat-number" ref="statRefs">{{ animatedNumber(stat.value) }}</span>
                  <span class="stat-label">{{ stat.label }}</span>
                </div>
                <div class="stat-trend" :class="stat.trend >= 0 ? 'up' : 'down'">
                  {{ stat.trend >= 0 ? '↑' : '↓' }} {{ Math.abs(stat.trend) }}%
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Tabs Section -->
        <div class="explore__content">
          <div class="tabs-wrapper">
            <el-tabs v-model="activeTab" class="explore-tabs" @tab-click="onTabClick">
              <!-- Tab 1: 心理资讯 -->
              <el-tab-pane label="📰 心理资讯" name="articles">
                <div class="tab-intro">
                  <p>精选心理学科普文章，帮助您更好地理解自己和他人</p>
                </div>
                <NewsPanel />
              </el-tab-pane>

              <!-- Tab 2: 时事新闻 -->
              <el-tab-pane label="🌍 时事新闻" name="news">
                <div class="tab-intro">
                  <p>实时追踪国内外重大新闻，用更广阔的视角看世界</p>
                </div>
                <NewsFeed :emotion="emotionStore.currentEmotion" />
              </el-tab-pane>

              <!-- Tab 3: 热门话题 -->
              <el-tab-pane label="🔥 热门话题" name="topics">
                <div class="tab-intro">
                  <p>探索情绪与心理领域的精选话题，发现你感兴趣的领域</p>
                </div>

                <!-- Topic Grid -->
                <div class="topics-grid">
                  <div
                    v-for="(topic, idx) in hotTopics"
                    :key="topic.id"
                    class="topic-card"
                    :style="{ animationDelay: `${idx * 0.08}s` }"
                    @click="navigateTopic(topic)"
                  >
                    <div class="topic-bg" :style="{ background: topic.gradient }"></div>
                    <div class="topic-glow" :style="{ background: topic.gradient }"></div>
                    <div class="topic-content">
                      <div class="topic-icon-wrapper" :style="{ background: topic.gradient }">
                        <span class="topic-icon">{{ topic.icon }}</span>
                      </div>
                      <h3 class="topic-title">{{ topic.title }}</h3>
                      <p class="topic-desc">{{ topic.desc }}</p>
                      <div class="topic-footer">
                        <span class="topic-count">{{ topic.count }} 篇文章</span>
                        <span class="topic-arrow">→</span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Topic Detail Section -->
                <div v-if="selectedTopic" class="topic-detail-section">
                  <div class="topic-detail-header" :style="{ background: selectedTopic.gradient }">
                    <button class="detail-back" @click="selectedTopic = null">← 返回话题列表</button>
                    <div class="detail-icon">{{ selectedTopic.icon }}</div>
                    <h2 class="detail-title">{{ selectedTopic.title }}</h2>
                    <p class="detail-desc">{{ selectedTopic.detailDesc || selectedTopic.desc }}</p>
                  </div>
                  <div class="detail-articles">
                    <div
                      v-for="(article, i) in selectedTopic.articles"
                      :key="i"
                      class="detail-article-card"
                      @click="openTopicArticle(article)"
                    >
                      <div class="detail-article-emoji">{{ article.emoji }}</div>
                      <div class="detail-article-text">
                        <h4 class="detail-article-title">{{ article.title }}</h4>
                        <p class="detail-article-summary">{{ article.summary }}</p>
                        <div class="detail-article-meta">
                          <span>{{ article.source }}</span>
                          <span>·</span>
                          <span>{{ article.readTime }} 分钟阅读</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>

          <!-- Recommended Reading Section -->
          <div class="recommended-section">
            <div class="recommended-header">
              <h2 class="recommended-title">📖 推荐阅读</h2>
              <p class="recommended-subtitle">基于你的情绪状态为你推荐优质内容</p>
            </div>
            <div class="recommended-scroll">
              <div
                v-for="(item, idx) in recommendedArticles"
                :key="item.id"
                class="recommended-card"
                :style="{ animationDelay: `${idx * 0.1}s` }"
                @click="openRecommended(item)"
              >
                <div class="rec-card-bg" :style="{ background: item.gradient }">
                  <span class="rec-emoji">{{ item.emoji }}</span>
                </div>
                <div class="rec-card-body">
                  <span class="rec-category-tag" :style="{ background: item.gradient }">{{ item.category }}</span>
                  <h3 class="rec-title">{{ item.title }}</h3>
                  <p class="rec-summary">{{ item.summary }}</p>
                  <div class="rec-footer">
                    <span class="rec-readtime">📖 {{ item.readTime }} 分钟</span>
                    <span class="rec-source">{{ item.source }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import Sidebar from '@/components/Sidebar.vue'
import Navbar from '@/components/Navbar.vue'
import EmotionParticles from '@/components/EmotionParticles.vue'
import NewsPanel from '@/components/NewsPanel.vue'
import NewsFeed from '@/components/NewsFeed.vue'
import { useEmotionStore } from '@/stores/emotion'

const emotionStore = useEmotionStore()
const activeTab = ref('articles')
const selectedTopic = ref(null)

// ==================== Stats ====================
const stats = ref([
  { icon: '📝', label: '文章总数', value: 12, trend: 8 },
  { icon: '📰', label: '新闻总数', value: 34, trend: 15 },
  { icon: '🏷️', label: '分类数', value: 10, trend: 5 },
  { icon: '🔄', label: '今日更新', value: 7, trend: 12 }
])

const animatedValues = ref(stats.value.map(() => 0))
let animationFrame = null

function animatedNumber(target) {
  return target
}

function animateCounters() {
  const duration = 1500
  const startTime = performance.now()
  const targets = stats.value.map(s => s.value)

  function step(currentTime) {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    const easeOut = 1 - Math.pow(1 - progress, 3)

    targets.forEach((target, i) => {
      animatedValues.value[i] = Math.floor(target * easeOut)
    })

    if (progress < 1) {
      animationFrame = requestAnimationFrame(step)
    }
  }

  animationFrame = requestAnimationFrame(step)
}

// ==================== Hot Topics ====================
const hotTopics = [
  {
    id: 'emotion-mgmt',
    icon: '💆',
    title: '情绪管理',
    desc: '学会识别、理解和管理自己的情绪，让情绪成为生活的助力而非阻力。',
    detailDesc: '情绪管理是心理健康的基石。从识别情绪触发点到建立健康的应对机制，这里汇聚了最实用的情绪管理方法和科学理论。',
    gradient: 'linear-gradient(135deg, #f6d365 0%, #fda085 100%)',
    count: 24,
    articles: [
      { emoji: '🧘', title: '情绪觉察日记：记录与理解你的情绪模式', summary: '通过每日情绪记录，识别情绪触发点和反应模式，逐步建立情绪自我觉察能力。', source: '心理科学', readTime: 8 },
      { emoji: '💪', title: '情绪韧性：如何在逆境中保持心理平衡', summary: '情绪韧性不是天生的，而是可以培养的。本文介绍经过实证的韧性训练方法。', source: '积极心理学', readTime: 10 },
      { emoji: '🌊', title: '接纳情绪：与负面情绪共处的智慧', summary: '试图消除负面情绪往往适得其反。学会接纳，才是情绪管理的最高境界。', source: '正念生活', readTime: 6 }
    ]
  },
  {
    id: 'meditation',
    icon: '🧘',
    title: '正念冥想',
    desc: '从正念入门到深度冥想练习，找回内心的平静与专注。',
    detailDesc: '正念冥想是一种训练注意力和觉察力的练习。无论你是初学者还是资深练习者，都能在这里找到适合你的内容和指导。',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    count: 18,
    articles: [
      { emoji: '🌅', title: '晨间冥想：用10分钟开启平静的一天', summary: '简单的晨间冥想练习，帮助你设定一天的正念基调，提升全天专注力。', source: '冥想指南', readTime: 5 },
      { emoji: '🌙', title: '身体扫描冥想：深度放松的完整引导', summary: '从头顶到脚尖，逐步放松身体的每一个部位，释放积累的紧张与压力。', source: '正念生活', readTime: 12 },
      { emoji: '💨', title: '呼吸的力量：4-7-8呼吸法详解', summary: '被誉为"神经系统遥控器"的4-7-8呼吸法，在90秒内帮助你平复情绪。', source: '健康时报', readTime: 4 }
    ]
  },
  {
    id: 'relationships',
    icon: '💕',
    title: '亲密关系',
    desc: '探索亲密关系的奥秘，学习沟通与相处的艺术。',
    detailDesc: '亲密关系是人生幸福的基石。从恋爱到婚姻，从亲情到友情，深入理解关系中动力与模式。',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    count: 15,
    articles: [
      { emoji: '💬', title: '非暴力沟通：让爱在对话中流动', summary: '学习用观察、感受、需要、请求四个步骤，化解冲突，建立深层连接。', source: '情感心理学', readTime: 9 },
      { emoji: '🤝', title: '依恋理论：理解你在关系中的行为模式', summary: '了解安全型、焦虑型和回避型依恋风格，找到改善关系的新视角。', source: '心理月刊', readTime: 11 },
      { emoji: '❤️', title: '爱的五种语言：找到你和伴侣的核心需求', summary: '肯定的言语、精心的时刻、接受礼物、服务的行动、身体的接触——你的是哪一种？', source: '亲密关系', readTime: 7 }
    ]
  },
  {
    id: 'workplace',
    icon: '💼',
    title: '职场心理',
    desc: '职场心理健康与个人成长，在职业道路上走得更远。',
    detailDesc: '职场不仅需要专业技能，更需要健康的心理状态。学会应对压力、管理人际关系、实现职业成长。',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    count: 20,
    articles: [
      { emoji: '🎯', title: '职业倦怠的早期信号与预防策略', summary: '识别职业倦怠的三大维度：情绪耗竭、去人格化和低成就感，及时采取干预措施。', source: '职场心理学', readTime: 8 },
      { emoji: '🤝', title: '职场人际关系的黄金法则', summary: '建立良好职场关系的六个核心原则，让工作环境成为你成长的沃土。', source: '组织行为学', readTime: 6 },
      { emoji: '📈', title: '成长型思维：在职场中持续进化的秘诀', summary: '相信能力可以发展的成长型思维，是职业成功最重要的心理素质之一。', source: '自我成长', readTime: 7 }
    ]
  },
  {
    id: 'self-growth',
    icon: '🌱',
    title: '自我成长',
    desc: '认识自己、接纳自己、超越自己，在成长路上遇见更好的自己。',
    detailDesc: '自我成长是一段持续终身的旅程。从自我觉察到行动突破，每一个阶段都值得认真对待。',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    count: 22,
    articles: [
      { emoji: '📔', title: '日记写作：通往自我认知的桥梁', summary: '持续日记写作如何帮助你理清思绪、发现模式、记录成长，成为自我认知的有力工具。', source: '心理科学', readTime: 8 },
      { emoji: '🎨', title: '发现你的优势：基于优势的自我发展', summary: '与其花大量精力弥补短板，不如识别并放大你的核心优势，这是最高效的成长路径。', source: '积极心理学', readTime: 9 },
      { emoji: '🌟', title: '走出舒适区：扩展边界的科学方法', summary: '舒适区之外才是成长发生的地方。学习如何安全而有效地扩展你的能力边界。', source: '自我成长杂志', readTime: 7 }
    ]
  },
  {
    id: 'sleep',
    icon: '😴',
    title: '睡眠健康',
    desc: '优质睡眠是身心健康的基础，掌握科学的睡眠方法。',
    detailDesc: '睡眠是情绪健康和身体修复的关键。了解睡眠科学，告别失眠困扰，拥抱每一个充满活力的清晨。',
    gradient: 'linear-gradient(135deg, #a8c0ff 0%, #3f2b96 100%)',
    count: 16,
    articles: [
      { emoji: '🌙', title: '睡眠周期：了解你的生物钟', summary: '人类的睡眠由多个90分钟的周期组成。了解睡眠周期，让你睡得更有效率。', source: '健康时报', readTime: 6 },
      { emoji: '📱', title: '数字排毒：睡前1小时远离屏幕', summary: '蓝光抑制褪黑素分泌，影响入睡质量。建立睡前数字排毒习惯，改善睡眠。', source: '睡眠医学', readTime: 5 },
      { emoji: '🛏️', title: '完美睡眠环境的科学配置指南', summary: '温度、光线、声音、床品...从科学角度打造你的理想睡眠空间。', source: '生活百科', readTime: 8 }
    ]
  }
]

// ==================== Recommended Articles ====================
const recommendedArticles = [
  {
    id: 'r1',
    emoji: '🧠',
    category: '心理知识',
    title: '情绪管理技巧：如何应对日常压力',
    summary: '学会识别和调节自己的情绪，掌握实用的压力管理方法，让生活更加从容。',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    readTime: 6,
    source: '心理学报',
    content: '在快节奏的现代生活中，压力无处不在。情绪管理不是压抑情绪，而是学会识别、接纳并适当地表达情绪。\n\n首先，培养自我觉察能力。每天花5分钟进行情绪检查，问问自己："我现在感觉如何？"给情绪命名是管理的第一步。\n\n其次，建立情绪缓冲机制。当你感到愤怒或焦虑时，试试"4-7-8呼吸法"：吸气4秒，屏息7秒，呼气8秒。这个简单的技巧能在90秒内平复神经系统。'
  },
  {
    id: 'r2',
    emoji: '🌿',
    category: '情绪疗愈',
    title: '正念冥想入门指南：从零开始的内心平静之旅',
    summary: '不需要任何基础，跟随这份指南开始你的正念冥想练习，找到内心的宁静。',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    readTime: 8,
    source: '正念生活',
    content: '正念冥想（Mindfulness Meditation）是一种训练注意力和觉察力的练习，已有数千年的历史。\n\n**第一步：找到舒适的姿势**\n坐在椅子或垫子上，保持脊柱挺直但不僵硬。双手放在膝盖上，闭上眼睛或柔和地看向前方。\n\n**第二步：关注呼吸**\n将注意力自然地放在呼吸上，感受空气进入和离开身体的感觉。不需要改变呼吸方式，只是观察。'
  },
  {
    id: 'r3',
    emoji: '💬',
    category: '情感沟通',
    title: '亲密关系沟通：让爱在对话中流动',
    summary: '学习有效的沟通技巧，化解亲密关系中的冲突，建立更深层的情感连接。',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    readTime: 9,
    source: '情感心理学',
    content: '良好的沟通是健康亲密关系的基石。以下是一些经过实践检验的沟通原则：\n\n**积极倾听**\n当伴侣说话时，放下手机，保持眼神接触。不只是听内容，还要感受对方的情绪。适当地点头和回应。\n\n**使用"我"陈述句**\n不说"你总是迟到"，而是说"当你迟到时，我感到不被重视"。前者是指责，后者是表达感受。'
  }
]

// ==================== Methods ====================
function onTabClick(tab) {
  // Reset topic detail when switching away
  selectedTopic.value = null
}

function navigateTopic(topic) {
  selectedTopic.value = topic
  window.scrollTo({ top: document.querySelector('.topics-grid').offsetTop - 80, behavior: 'smooth' })
}

function openTopicArticle(article) {
  // Placeholder for opening article detail
  console.log('Open article:', article.title)
}

function openRecommended(item) {
  console.log('Open recommended:', item.title)
}

// ==================== Lifecycle ====================
onMounted(() => {
  animateCounters()
})

onUnmounted(() => {
  if (animationFrame) {
    cancelAnimationFrame(animationFrame)
  }
})
</script>

<style lang="scss" scoped>
.explore-layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg-primary);
}

.page-container {
  flex: 1;
  margin-left: var(--sidebar-width);
  position: relative;
}

.page-content {
  position: relative;
  min-height: calc(100vh - var(--navbar-height));
}

// ==================== Hero Banner ====================
.hero-banner {
  position: relative;
  padding: 48px 32px 40px;
  margin: 16px 20px 20px;
  border-radius: var(--border-radius-lg);
  overflow: hidden;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 50%, rgba(162, 78, 163, 0.1) 100%);
  border: 1px solid var(--border-color);
}

.hero-bg-gradient {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 20% 50%, rgba(102, 126, 234, 0.12) 0%, transparent 50%),
              radial-gradient(ellipse at 80% 50%, rgba(162, 78, 163, 0.08) 0%, transparent 50%);
  pointer-events: none;
}

.hero-bg-pattern {
  position: absolute;
  inset: 0;
  opacity: 0.03;
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%239C92AC' fill-opacity='0.4'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 1;
}

.hero-text {
  text-align: center;
  margin-bottom: 32px;
}

.hero-title {
  font-size: 2rem;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0 0 8px;
  letter-spacing: 2px;
  background: linear-gradient(135deg, var(--emotion-primary), var(--emotion-secondary));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 0.95rem;
  color: var(--text-muted);
  margin: 0;
  line-height: 1.6;
}

// Stats
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: var(--bg-glass);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;
}

.stat-card:hover {
  transform: translateY(-3px);
  border-color: var(--emotion-primary);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  font-size: 1.8rem;
  flex-shrink: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-number {
  font-size: 1.6rem;
  font-weight: 800;
  color: var(--text-primary);
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-muted);
  font-weight: 500;
}

.stat-trend {
  margin-left: auto;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 12px;
  flex-shrink: 0;

  &.up {
    color: #43e97b;
    background: rgba(67, 233, 123, 0.12);
  }

  &.down {
    color: #ff6b6b;
    background: rgba(255, 107, 107, 0.12);
  }
}

// ==================== Content ====================
.explore__content {
  padding: 8px 20px 48px;
  position: relative;
  z-index: 2;
}

.tab-intro {
  text-align: center;
  margin-bottom: 16px;

  p {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin: 0;
    line-height: 1.5;
  }
}

// ==================== Tabs ====================
.tabs-wrapper {
  :deep(.el-tabs) {
    --el-tabs-header-height: 48px;
  }

  :deep(.el-tabs__header) {
    margin: 0 0 18px;
    border-bottom: 1px solid var(--border-color);
    background: var(--bg-glass);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border-radius: var(--border-radius-md);
    padding: 4px 6px;
  }

  :deep(.el-tabs__nav-wrap) {
    &::after { display: none; }
  }

  :deep(.el-tabs__nav) {
    border: none;
    float: none;
    display: flex;
    gap: 4px;
  }

  :deep(.el-tabs__item) {
    height: 40px;
    line-height: 40px;
    padding: 0 20px;
    border: none !important;
    border-radius: var(--border-radius-sm);
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--text-secondary);
    transition: all var(--transition-normal);
    font-family: var(--font-family);

    &:hover {
      color: var(--emotion-primary);
      background: var(--emotion-glow);
    }

    &.is-active {
      color: var(--text-on-primary);
      background: var(--emotion-gradient);
      box-shadow: 0 4px 15px var(--emotion-shadow);
    }
  }

  :deep(.el-tabs__active-bar) { display: none; }
  :deep(.el-tabs__content) { padding: 0; }
}

// ==================== Topics Grid ====================
.topics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.topic-card {
  position: relative;
  border-radius: var(--border-radius-md);
  overflow: hidden;
  cursor: pointer;
  animation: fadeInUp 0.5s ease both;
  transition: all var(--transition-normal);
  border: 1px solid var(--border-color);
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  min-height: 200px;
}

.topic-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.15);
  border-color: transparent;
}

.topic-card:hover .topic-glow {
  opacity: 0.2;
  transform: scale(1.3);
}

.topic-bg {
  position: absolute;
  inset: 0;
  opacity: 0.06;
  pointer-events: none;
}

.topic-glow {
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  opacity: 0;
  pointer-events: none;
  transition: all 0.6s ease;
  filter: blur(50px);
}

.topic-content {
  position: relative;
  z-index: 1;
  padding: 24px 22px;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.topic-icon-wrapper {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 14px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.topic-icon {
  font-size: 1.5rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.topic-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px;
}

.topic-desc {
  font-size: 0.8rem;
  color: var(--text-muted);
  line-height: 1.5;
  margin: 0 0 auto;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.topic-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.topic-count {
  font-size: 0.75rem;
  color: var(--text-muted);
  font-weight: 500;
}

.topic-arrow {
  font-size: 1rem;
  color: var(--emotion-primary);
  transition: all var(--transition-fast);
}

.topic-card:hover .topic-arrow {
  transform: translateX(4px);
}

// ==================== Topic Detail ====================
.topic-detail-section {
  margin-top: 24px;
  animation: fadeInUp 0.4s ease both;
}

.topic-detail-header {
  position: relative;
  border-radius: var(--border-radius-md);
  padding: 32px 28px;
  color: #fff;
  text-align: center;
  overflow: hidden;
  margin-bottom: 20px;
}

.detail-back {
  position: absolute;
  top: 16px;
  left: 16px;
  padding: 6px 14px;
  border: none;
  border-radius: var(--border-radius-xl);
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(8px);
  color: #fff;
  font-size: 0.8rem;
  cursor: pointer;
  font-family: var(--font-family);
  transition: all var(--transition-fast);
}

.detail-back:hover {
  background: rgba(255, 255, 255, 0.3);
}

.detail-icon {
  font-size: 3rem;
  margin-bottom: 12px;
  filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.15));
}

.detail-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 10px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.detail-desc {
  font-size: 0.9rem;
  opacity: 0.9;
  margin: 0;
  max-width: 600px;
  margin: 0 auto;
  line-height: 1.6;
}

.detail-articles {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.detail-article-card {
  display: flex;
  gap: 16px;
  padding: 18px 20px;
  border-radius: var(--border-radius-md);
  background: var(--bg-glass);
  border: 1px solid var(--border-color);
  cursor: pointer;
  transition: all var(--transition-normal);
}

.detail-article-card:hover {
  transform: translateX(6px);
  border-color: var(--emotion-primary);
  box-shadow: var(--shadow-sm);
}

.detail-article-emoji {
  font-size: 2rem;
  flex-shrink: 0;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-card);
  border-radius: 12px;
}

.detail-article-text {
  flex: 1;
  min-width: 0;
}

.detail-article-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 6px;
  line-height: 1.4;
}

.detail-article-summary {
  font-size: 0.82rem;
  color: var(--text-muted);
  margin: 0 0 8px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.detail-article-meta {
  display: flex;
  gap: 6px;
  font-size: 0.72rem;
  color: var(--text-muted);
}

// ==================== Recommended Section ====================
.recommended-section {
  margin-top: 40px;
  padding-top: 32px;
  border-top: 1px solid var(--border-color);
}

.recommended-header {
  text-align: center;
  margin-bottom: 24px;
}

.recommended-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 6px;
}

.recommended-subtitle {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin: 0;
}

.recommended-scroll {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
}

.recommended-card {
  border-radius: var(--border-radius-md);
  overflow: hidden;
  cursor: pointer;
  animation: fadeInUp 0.5s ease both;
  transition: all var(--transition-normal);
  border: 1px solid var(--border-color);
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
}

.recommended-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.12);
  border-color: transparent;
}

.rec-card-bg {
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.rec-emoji {
  font-size: 3rem;
  filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.15));
  transition: all var(--transition-normal);
}

.recommended-card:hover .rec-emoji {
  transform: scale(1.15) rotate(-5deg);
}

.rec-card-body {
  padding: 18px 20px 20px;
}

.rec-category-tag {
  display: inline-block;
  padding: 3px 12px;
  border-radius: 12px;
  font-size: 0.65rem;
  font-weight: 600;
  color: #fff;
  letter-spacing: 0.5px;
  margin-bottom: 10px;
}

.rec-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.rec-summary {
  font-size: 0.8rem;
  color: var(--text-muted);
  line-height: 1.5;
  margin: 0 0 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.rec-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.rec-readtime {
  font-size: 0.72rem;
  color: var(--text-muted);
}

.rec-source {
  font-size: 0.72rem;
  color: var(--emotion-primary);
  font-weight: 500;
}

// ==================== Animations ====================
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

// ==================== Responsive ====================
@media (max-width: 1200px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .topics-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .recommended-scroll {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .page-container {
    margin-left: 0;
  }

  .hero-banner {
    margin: 12px 12px 16px;
    padding: 32px 20px 28px;
    margin-top: 76px;
  }

  .hero-title {
    font-size: 1.5rem;
  }

  .hero-subtitle {
    font-size: 0.82rem;
  }

  .stats-row {
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }

  .stat-card {
    padding: 14px 16px;
  }

  .stat-number {
    font-size: 1.3rem;
  }

  .stat-icon {
    font-size: 1.4rem;
  }

  .explore__content {
    padding: 8px 12px 32px;
  }

  .tabs-wrapper {
    :deep(.el-tabs__item) {
      padding: 0 14px;
      font-size: 0.82rem;
    }
  }

  .topics-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .topic-card {
    min-height: 160px;
  }

  .recommended-scroll {
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .topic-detail-header {
    padding: 28px 20px 24px;
  }

  .detail-title {
    font-size: 1.2rem;
  }
}

@media (max-width: 480px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }

  .stat-card {
    padding: 12px;
  }

  .stat-number {
    font-size: 1.1rem;
  }

  .stat-icon {
    font-size: 1.2rem;
  }

  .stat-trend {
    font-size: 0.65rem;
    padding: 2px 6px;
  }

  .tabs-wrapper {
    :deep(.el-tabs__item) {
      padding: 0 10px;
      font-size: 0.78rem;
    }
  }

  .topic-content {
    padding: 18px 16px;
  }

  .topic-icon-wrapper {
    width: 40px;
    height: 40px;
    font-size: 1.2rem;
  }

  .rec-card-bg {
    height: 100px;
  }

  .rec-emoji {
    font-size: 2.5rem;
  }
}
</style>
