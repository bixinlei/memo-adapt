<template>
  <div class="news-feed">
    <!-- Featured Hero Headline -->
    <div
      v-if="featuredNews && !searchQuery && !activeCategory"
      class="featured-hero"
      @click="openDetail(featuredNews)"
    >
      <div class="hero-overlay" :style="{ background: getCategoryGradient(featuredNews.category) }"></div>
      <div class="hero-content">
        <div class="hero-emoji">{{ featuredNews.emoji || getCategoryEmoji(featuredNews.category) }}</div>
        <div class="hero-category-tag">{{ featuredNews.category }}</div>
        <h2 class="hero-title">{{ featuredNews.title }}</h2>
        <p class="hero-summary">{{ featuredNews.summary }}</p>
        <div class="hero-meta">
          <span class="hero-source">{{ featuredNews.source }}</span>
          <span class="hero-divider">·</span>
          <span class="hero-date">{{ formatDate(featuredNews.date) }}</span>
          <span class="hero-divider">·</span>
          <span class="hero-readtime">📖 {{ featuredNews.readTime || 3 }} 分钟</span>
        </div>
        <div class="hero-badge">🔥 热门</div>
      </div>
    </div>

    <!-- Trending Bar -->
    <div v-if="trendingList.length > 0" class="trending-section">
      <div class="trending-header">
        <span class="trending-icon">🔥</span>
        <span class="trending-label">实时热点</span>
        <span class="trending-badge">LIVE</span>
      </div>
      <div class="trending-scroll" ref="trendingScrollRef">
        <div
          v-for="(item, index) in trendingList"
          :key="item.id"
          class="trending-item"
          :style="{ animationDelay: `${index * 0.05}s` }"
          @click="openDetail(item)"
        >
          <span class="trending-rank" :class="`rank-${index + 1}`">{{ index + 1 }}</span>
          <span class="trending-title">{{ item.title }}</span>
          <span class="trending-hot">
            🔥 {{ formatHotScore(item.hot_score || item.score || 0) }}
          </span>
        </div>
      </div>
    </div>

    <!-- Toolbar -->
    <div class="feed-toolbar">
      <div class="search-bar">
        <svg class="search-icon" viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
          <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          placeholder="搜索新闻关键词..."
          @input="onSearchInput"
        />
        <button v-if="searchQuery" class="search-clear" @click="clearSearch">✕</button>
        <div v-if="searchSuggestions.length > 0 && searchQuery" class="search-suggestions">
          <div
            v-for="s in searchSuggestions"
            :key="s"
            class="suggestion-item"
            @click="selectSuggestion(s)"
          >
            🔍 {{ s }}
          </div>
        </div>
      </div>
      <button class="refresh-btn" :class="{ refreshing: isRefreshing }" @click="refreshData" title="刷新新闻">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="23 4 23 10 17 10" />
          <polyline points="1 20 1 14 7 14" />
          <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
        </svg>
      </button>
    </div>

    <!-- Category Tabs -->
    <div class="category-tabs" ref="categoryTabsRef">
      <button
        v-for="cat in categories"
        :key="cat.key"
        :class="['cat-tab', { active: activeCategory === cat.key }]"
        @click="switchCategory(cat.key)"
      >
        <span class="cat-icon">{{ cat.icon }}</span>
        <span class="cat-label">{{ cat.label }}</span>
      </button>
    </div>

    <!-- Skeleton Loading -->
    <div v-if="loading && displayedList.length === 0" class="skeleton-grid">
      <div v-for="n in 8" :key="n" class="skeleton-card" :style="{ animationDelay: `${n * 0.06}s` }">
        <div class="skeleton-emoji"></div>
        <div class="skeleton-body">
          <div class="skeleton-line w-70"></div>
          <div class="skeleton-line w-90"></div>
          <div class="skeleton-line w-50"></div>
          <div class="skeleton-line-group">
            <div class="skeleton-line w-25"></div>
            <div class="skeleton-line w-20"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- News Grid -->
    <div v-else class="news-grid">
      <transition-group name="card" tag="div" class="news-grid-inner">
        <div
          v-for="(news, index) in displayedList"
          :key="news.id || index"
          class="news-card"
          :style="{ animationDelay: `${index * 0.06}s` }"
          @click="openDetail(news)"
        >
          <div class="card-glass-bg" :style="{ background: getCategoryGradient(news.category) }"></div>
          <div class="card-glow" :style="{ background: getCategoryGradient(news.category) }"></div>
          <div class="card-content">
            <div class="card-emoji" :style="{ background: getCategoryGradient(news.category) }">
              {{ news.emoji || getCategoryEmoji(news.category) }}
            </div>
            <div class="card-text">
              <div class="card-category-row">
                <span class="card-cat-tag" :style="{ background: getCategoryGradient(news.category) }">
                  {{ news.category }}
                </span>
                <span class="card-readtime-badge">📖 {{ news.readTime || 3 }}分</span>
              </div>
              <h3 class="card-title">{{ news.title }}</h3>
              <p class="card-summary">{{ news.summary || truncateText(news.content, 80) }}</p>
              <div v-if="news.tags && news.tags.length" class="card-tags">
                <span v-for="tag in news.tags.slice(0, 3)" :key="tag" class="card-tag">#{{ tag }}</span>
              </div>
              <div class="card-footer">
                <span class="card-source">
                  <svg viewBox="0 0 24 24" width="12" height="12" fill="currentColor" style="margin-right: 3px;">
                    <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 14l-5-5 1.41-1.41L12 14.17l4.59-4.58L18 11l-6 6z"/>
                  </svg>
                  {{ news.source || '未知来源' }}
                </span>
                <span class="card-date">{{ formatDate(news.date || news.created_at) }}</span>
                <span class="card-hot">
                  🔥 {{ formatHotScore(news.hot_score || news.score || 0) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </transition-group>

      <!-- Empty State -->
      <div v-if="!loading && displayedList.length === 0" class="empty-state">
        <div class="empty-icon">📰</div>
        <p class="empty-text">暂无相关新闻</p>
        <button class="empty-retry" @click="refreshData">点击刷新</button>
      </div>
    </div>

    <!-- Load More -->
    <div v-if="displayedList.length > 0 && !loading" class="pagination-area">
      <div v-if="hasMore" class="load-more-wrapper">
        <button
          class="load-more-btn"
          :class="{ loading: loadingMore }"
          :disabled="loadingMore"
          @click="loadMore"
        >
          <span v-if="loadingMore" class="load-more-spinner"></span>
          <span>{{ loadingMore ? '加载中...' : '加载更多新闻' }}</span>
        </button>
      </div>
      <div v-else class="no-more">
        <span class="no-more-line"></span>
        <span class="no-more-text">已加载全部 {{ totalCount }} 条新闻</span>
        <span class="no-more-line"></span>
      </div>
    </div>

    <!-- Detail Modal -->
    <Teleport to="body">
      <transition name="modal">
        <div v-if="detailVisible" class="news-modal-overlay" @click.self="closeDetail">
          <div class="news-modal">
            <div class="modal-header" :style="{ background: detailNews ? getCategoryGradient(detailNews.category) : '' }">
              <div class="modal-emoji">{{ detailNews?.emoji || getCategoryEmoji(detailNews?.category) }}</div>
              <h2 class="modal-title">{{ detailNews?.title }}</h2>
              <div class="modal-meta">
                <span class="modal-source">{{ detailNews?.source || '未知来源' }}</span>
                <span class="modal-divider">·</span>
                <span class="modal-date">{{ formatDate(detailNews?.date || detailNews?.created_at) }}</span>
                <span class="modal-divider">·</span>
                <span class="modal-hot">🔥 {{ formatHotScore(detailNews?.hot_score || detailNews?.score || 0) }}</span>
                <span class="modal-divider">·</span>
                <span class="modal-readtime">📖 {{ detailNews?.readTime || 3 }} 分钟阅读</span>
              </div>
              <div class="modal-category-badge">{{ detailNews?.category }}</div>
              <button class="modal-close" @click="closeDetail">✕</button>
            </div>
            <div class="modal-body">
              <div class="modal-content" v-html="renderContent(detailNews?.content || detailNews?.full_content || detailNews?.summary || '')"></div>
              <div v-if="detailNews?.tags && detailNews.tags.length" class="modal-tags">
                <span v-for="tag in detailNews.tags" :key="tag" class="modal-tag">#{{ tag }}</span>
              </div>
              <div v-if="detailNews?.url" class="modal-source-link">
                <a :href="detailNews.url" target="_blank" rel="noopener noreferrer">查看原文 →</a>
              </div>
              <!-- Related News -->
              <div v-if="relatedNews.length > 0" class="related-news-section">
                <h4 class="related-title">📌 相关新闻</h4>
                <div class="related-list">
                  <div
                    v-for="r in relatedNews"
                    :key="r.id"
                    class="related-item"
                    @click="switchToNews(r)"
                  >
                    <span class="related-emoji">{{ r.emoji || getCategoryEmoji(r.category) }}</span>
                    <div class="related-text">
                      <span class="related-name">{{ r.title }}</span>
                      <span class="related-meta">{{ r.source }} · 🔥 {{ formatHotScore(r.hot_score || r.score || 0) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { newsAPI } from '@/api'

const props = defineProps({
  emotion: { type: String, default: null }
})
const emit = defineEmits(['news-count', 'category-change'])

// ==================== State ====================
const categories = ref([
  { key: '', label: '全部', icon: '📋' },
  { key: '时事要闻', label: '时事要闻', icon: '🌐' },
  { key: '科技', label: '科技', icon: '💻' },
  { key: '财经', label: '财经', icon: '💰' },
  { key: '娱乐', label: '娱乐', icon: '🎬' },
  { key: '体育', label: '体育', icon: '⚽' },
  { key: '健康', label: '健康', icon: '🏥' },
  { key: '教育', label: '教育', icon: '📚' },
  { key: '国际', label: '国际', icon: '🌍' },
  { key: '社会', label: '社会', icon: '🏙️' },
  { key: '法治', label: '法治', icon: '⚖️' }
])

const activeCategory = ref('')
const searchQuery = ref('')
const newsList = ref([])
const trendingList = ref([])
const loading = ref(false)
const loadingMore = ref(false)
const isRefreshing = ref(false)
const hasMore = ref(true)
const currentPage = ref(1)
const pageSize = ref(12)
const totalCount = ref(0)
const detailVisible = ref(false)
const detailNews = ref(null)
const searchTimer = ref(null)
const categoryTabsRef = ref(null)
const trendingScrollRef = ref(null)

// ==================== Local News Database (30+ articles) ====================
const localNewsDatabase = [
  // 时事要闻 (6)
  { id: 'n1', title: '2025全国两会圆满闭幕 多项民生议案获通过', category: '时事要闻', summary: '本次两会审议通过了关于医疗改革、教育公平和养老保障等多项重要民生议案，标志我国社会治理迈上新台阶。', content: '2025年全国两会于日前在北京圆满闭幕。本次大会审议并通过了多项关乎国计民生的重要议案，涵盖医疗改革深化、教育资源均衡配置、养老保险全国统筹等核心议题。代表们积极建言献策，充分展现了全过程人民民主的优越性。会议期间共收到代表建议超过8000件，创历史新高。其中关于"加强基层医疗体系建设"的提案获得广泛关注，预计将在未来三年内投入专项资金超过500亿元。', source: '新华社', date: '2025-03-12', hot_score: 9850, emoji: '🏛️', readTime: 5, tags: ['两会', '民生', '政策'] },
  { id: 'n2', title: '我国成功发射新一代气象卫星「风云七号」', category: '时事要闻', summary: '新一代气象卫星成功入轨，将大幅提升我国天气预报和气候变化监测能力。', content: '今天凌晨4时22分，我国在文昌航天发射场使用长征五号乙运载火箭成功将「风云七号」气象卫星送入预定轨道。该卫星搭载了最新一代的红外成像仪和大气探测仪，可实现对全球天气系统每10分钟一次的快速扫描，精度较上一代提升超过40%。这将极大增强我国对台风、暴雨等极端天气的预警能力，为防灾减灾提供更有力的数据支撑。', source: '央视新闻', date: '2025-03-10', hot_score: 9200, emoji: '🛰️', readTime: 4, tags: ['航天', '气象', '科技'] },
  { id: 'n3', title: '中欧班列年度开行突破2万列 贸易通道持续扩容', category: '时事要闻', summary: '中欧班列作为一带一路的标志性项目，今年开行量再创新高，为全球经济复苏注入强劲动力。', content: '截至3月，中欧班列今年累计开行已突破2万列，同比增长15%，运送货物总价值超过800亿美元。班列线路已覆盖欧洲24个国家的200多个城市，运输货物品类从最初的电子产品、日用百货扩展到新能源汽车、精密仪器、冷链食品等高端产品。波兰马拉舍维奇、德国汉堡等主要枢纽站场吞吐量持续攀升，中欧经贸往来呈现蓬勃发展态势。', source: '经济日报', date: '2025-03-08', hot_score: 8700, emoji: '🚂', readTime: 5, tags: ['一带一路', '贸易', '经济'] },
  { id: 'n4', title: '全国碳排放权交易市场扩容 钢铁水泥行业纳入', category: '时事要闻', summary: '碳市场扩容意味着更多高耗能企业将被纳入碳排放管控体系，助力实现「双碳」目标。', content: '生态环境部宣布，自今年4月起，全国碳排放权交易市场将正式纳入钢铁和水泥两大行业，届时覆盖企业的碳排放总量将占全国总量的60%以上。新纳入企业需要在6个月内完成碳排放配额核定和交易系统接入。业内专家指出，碳市场扩容将有效推动传统高耗能行业绿色转型，预计每年可减少碳排放约1.2亿吨。', source: '中国环境报', date: '2025-03-06', hot_score: 8100, emoji: '🌱', readTime: 4, tags: ['碳中和', '环保', '经济'] },
  { id: 'n5', title: '粤港澳大湾区跨境数据流动试点正式启动', category: '时事要闻', summary: '大湾区数据流动试点将促进科研、金融、医疗等领域的数据互通，打造数字经济发展新高地。', content: '国家网信办联合粤港澳三地政府宣布，粤港澳大湾区跨境数据流动试点正式启动。首批试点涵盖生物医药研发、跨境金融服务、智慧城市管理三个领域，将在深圳前海、珠海横琴、广州南沙等区域率先实施。试点将建立数据分级分类管理制度，在确保数据安全的前提下，推动科研数据、征信信息等有序流动，预计将带动大湾区数字经济规模增长超过3000亿元。', source: '南方日报', date: '2025-03-04', hot_score: 7800, emoji: '🌉', readTime: 4, tags: ['大湾区', '数字经济', '政策'] },
  { id: 'n6', title: '新型智能电网调度系统投运 供电可靠性达99.99%', category: '时事要闻', summary: '新一代电网调度系统融合AI技术，实现了电力负荷的精准预测与智能调度。', content: '国家电网宣布，自主研发的第三代智能电网调度系统已在华北、华东地区正式投入运行。该系统基于深度学习算法和数字孪生技术，可对未来7天的电力负荷进行精准预测，调度决策响应时间从原来的分钟级缩短至秒级。自投运以来，区域供电可靠性提升至99.99%，年均停电时间从原来的52分钟降至不到5分钟，惠及超过3亿居民用户。', source: '科技日报', date: '2025-03-01', hot_score: 7400, emoji: '⚡', readTime: 5, tags: ['能源', 'AI', '基础设施'] },

  // 科技 (4)
  { id: 'n7', title: '量子计算突破：超导量子比特相干时间突破1小时', category: '科技', summary: '我国科研团队在量子计算领域取得重大突破，为实用化量子计算机奠定了关键基础。', content: '中国科学技术大学潘建伟团队宣布，成功将超导量子比特的相干时间提升至1小时以上，打破了此前由美国Google保持的纪录。相干时间是量子计算中最关键的指标之一，它决定了量子比特能够维持量子态进行有效运算的时间窗口。这一突破意味着量子纠错码可以实现更高效率的运行，距离实用化通用量子计算机又近了一大步。国际顶级学术期刊《自然》发表了这项成果。', source: '科技日报', date: '2025-03-11', hot_score: 9600, emoji: '⚛️', readTime: 6, tags: ['量子计算', '科研', '突破'] },
  { id: 'n8', title: '国产大模型突破千亿参数 多项基准测试登顶', category: '科技', summary: '最新发布的国产AI大模型在语义理解、代码生成等多项评测中超越GPT-4等同级别模型。', content: '国内AI企业智谱AI今日发布了最新一代通用大模型GLM-7，该模型参数量达到1300亿，在MMLU、HumanEval、GSM8K等多项国际权威基准测试中均取得领先成绩，部分指标超越GPT-4和Claude 3。GLM-7采用了创新的混合专家架构和多阶段训练策略，训练效率较上一代提升3倍。该模型已在医疗诊断辅助、法律文书生成、教育个性化辅导等场景中开始应用测试。', source: '澎湃新闻', date: '2025-03-09', hot_score: 9400, emoji: '🤖', readTime: 5, tags: ['AI', '大模型', '国产'] },
  { id: 'n9', title: '全球首条全固态电池产线在深圳正式投产', category: '科技', summary: '全固态电池量产将彻底改变电动汽车和储能行业的格局，续航里程有望翻倍。', content: '宁德时代宣布全球首条全固态电池量产线在深圳正式投产，年产能设计为10GWh。该固态电池采用硫化物电解质路线，能量密度达到500Wh/kg，是当前主流三元锂电池的两倍以上，充电速度提升至15分钟充至80%，且在高温和低温环境下的安全性显著提高。首批产品将供应给多家头部新能源汽车厂商，预计搭载该电池的车型续航里程将突破1000公里。', source: '第一财经', date: '2025-03-07', hot_score: 9100, emoji: '🔋', readTime: 5, tags: ['新能源', '电池', '汽车'] },
  { id: 'n10', title: '脑机接口临床试验取得重大进展 瘫痪患者恢复运动能力', category: '科技', summary: '无线脑机接口系统帮助三名完全瘫痪患者实现了自主操控外部设备，重获生活自理能力。', content: '北京脑科学与类脑研究中心宣布，其自主研发的无线高通道脑机接口系统在临床试验中取得突破性成果。三名因脊髓损伤导致完全瘫痪的患者接受了脑机接口芯片植入手术，术后通过意念控制机械臂成功完成了喝水、吃饭、打字等日常操作。其中一名患者经过4周训练后，打字速度达到了每分钟42个字符。该技术采用了近场无线供电和数据传输方案，植入体无需外接电池，极大降低了感染风险。', source: '人民网', date: '2025-03-03', hot_score: 8800, emoji: '🧠', readTime: 7, tags: ['脑机接口', '医疗', '突破'] },

  // 财经 (4)
  { id: 'n11', title: 'A股市场全面注册制改革一周年 成效显著', category: '财经', summary: '注册制改革实施一年来，IPO审核效率大幅提升，市场生态持续优化。', content: '自去年3月全面注册制落地以来，A股市场已有一周年。统计数据显示，一年来共有386家企业通过注册制成功上市，IPO融资总额超过4600亿元。审核周期从原来的平均18个月缩短至8个月左右，企业上市可预期性显著增强。与此同时，退市制度也同步完善，一年内共有42家不符合标准的企业被强制退市，市场优胜劣汰机制得以真正发挥。投资者保护方面，证券集体诉讼制度进一步完善，投资者赔偿金额累计超过12亿元。', source: '证券时报', date: '2025-03-11', hot_score: 8300, emoji: '📈', readTime: 5, tags: ['A股', '注册制', '改革'] },
  { id: 'n12', title: '数字人民币跨境支付试点扩展至30个国家', category: '财经', summary: '数字人民币国际化步伐加快，已成为全球最广泛推进的央行数字货币之一。', content: '中国人民银行宣布，数字人民币跨境支付试点已扩展至30个国家和地区，涵盖东南亚、中东、非洲及拉美等区域。过去一年，跨境支付交易额突破800亿元人民币，较上年增长超过400%。数字人民币在跨境贸易结算、侨汇汇款、旅游消费等场景中的应用日趋成熟，交易手续费较传统跨境支付降低约60%。国际清算银行(BIS)在其年度报告中指出，数字人民币在技术架构和场景覆盖方面均处于全球央行数字货币领先地位。', source: '金融时报', date: '2025-03-09', hot_score: 8400, emoji: '💳', readTime: 4, tags: ['数字人民币', '跨境支付', '金融'] },
  { id: 'n13', title: '新能源汽车出口量跃居全球第一 占比超35%', category: '财经', summary: '中国新能源汽车凭借技术和成本优势，在全球市场持续扩大份额，出口量再创新高。', content: '海关总署公布的最新数据显示，今年1-2月我国新能源汽车出口量达到45万辆，同比增长68%，占全球新能源汽车出口总量的35.7%，首次跃居全球第一。其中，对东盟、欧盟和中东地区的出口增长最为显著，分别增长82%、56%和120%。比亚迪、上汽、蔚来等品牌的海外销量均创历史新高。中国汽车工业协会指出，随着海外工厂陆续投产，本地化供应能力将进一步增强，预计全年出口量有望突破300万辆。', source: '经济参考报', date: '2025-03-07', hot_score: 8900, emoji: '🚗', readTime: 4, tags: ['新能源车', '出口', '汽车'] },
  { id: 'n14', title: '个人养老金制度全面推广 开户人数突破8000万', category: '财经', summary: '作为养老保障体系第三支柱，个人养老金制度在全国推广后获得广泛关注和参与。', content: '人社部宣布个人养老金制度自全国推广以来，开户人数已突破8000万人，缴费总额超过1200亿元。参与群体中，30-45岁中青年占比最高，达到58%，显示年轻一代的养老规划意识显著增强。产品方面，养老目标基金、专属商业养老保险和特定养老储蓄三大类产品合计超过500款，年化收益率区间在2.5%-6%之间。专家建议，个人养老金适合作为基本养老保险和企业年金的补充，长期定投能有效提升退休后的生活保障水平。', source: '中国证券报', date: '2025-03-05', hot_score: 7900, emoji: '🏦', readTime: 5, tags: ['养老金', '理财', '民生'] },

  // 娱乐 (3)
  { id: 'n15', title: '华语科幻电影《星际归途》票房突破50亿 创影史纪录', category: '娱乐', summary: '国产科幻大片以顶尖视觉效果和深刻人文内核赢得观众口碑，票房和评分双双登顶。', content: '由郭帆导演执导的华语科幻大片《星际归途》上映30天累计票房突破50亿元人民币，超越《战狼2》成为中国影史票房冠军。影片在IMDb评分8.6分，豆瓣评分9.1分，实现了票房与口碑的双丰收。影片讲述了在太阳危机背景下，人类团结一致、寻找新家园的故事，其震撼的视觉效果和深刻的哲学思考引发广泛讨论。国际媒体称赞该片证明了中国电影工业已达到世界一流水平。', source: '猫眼电影', date: '2025-03-10', hot_score: 9700, emoji: '🎬', readTime: 4, tags: ['电影', '科幻', '国产'] },
  { id: 'n16', title: '故宫博物院「数字文物库」上线 百万件文物高清可查', category: '娱乐', summary: '通过数字化技术，故宫将百万件珍贵文物以超高精度呈现在公众面前，足不出户即可欣赏。', content: '故宫博物院正式上线「数字文物库」二期工程，新增文物数字化藏品超过60万件，使线上可查阅的文物总数突破100万件。所有文物均采用8K超高清拍摄，支持任意角度放大查看细节，部分珍贵文物还配有3D模型和VR展厅功能。用户可以通过关键词、年代、材质、用途等多维度进行精准检索。上线首日访问量即突破5000万次，服务器一度拥堵。故宫博物院院长表示，数字化是文物保护和文化传播的必然趋势。', source: '光明日报', date: '2025-03-08', hot_score: 8600, emoji: '🏛️', readTime: 4, tags: ['故宫', '数字化', '文化'] },
  { id: 'n17', title: '华语乐坛新生代歌手全球巡演一票难求', category: '娱乐', summary: '中国新生代音乐人海外影响力持续扩大，全球巡演门票开售即秒罄。', content: '华语新生代歌手代表张艺兴、邓紫棋、周深等相继开启全球巡演，在北美、欧洲、东南亚等地区的演出门票均在上线数分钟内售罄。据票务平台统计，海外观众中非华裔占比已达到45%，显示华语音乐正在突破语言和文化壁垒。Spotify数据显示，华语歌曲在海外流媒体平台的播放量同比增长了120%，中国音乐在全球主流音乐市场中的存在感日益增强。', source: '腾讯娱乐', date: '2025-03-06', hot_score: 8200, emoji: '🎵', readTime: 3, tags: ['音乐', '巡演', '文化输出'] },

  // 体育 (3)
  { id: 'n18', title: '中国女足亚洲杯蝉联冠军 铿锵玫瑰再度绽放', category: '体育', summary: '中国女足在亚洲杯决赛中逆转击败日本队，成功卫冕冠军，展现顽强拼搏精神。', content: '在刚刚结束的女足亚洲杯决赛中，中国女足在上半场先失一球的情况下，下半场连入两球，最终2:1逆转击败日本女足，成功卫冕亚洲杯冠军。这场比赛吸引了超过2亿中国观众收看直播。队长王霜在赛后表示："我们从未放弃过，这就是中国女足的精神。"主教练水庆霞的战术调整和球员们的顽强意志受到媒体和球迷的一致称赞。这也是中国女足历史上第10次获得亚洲杯冠军。', source: '体坛周报', date: '2025-03-12', hot_score: 9500, emoji: '⚽', readTime: 4, tags: ['女足', '亚洲杯', '冠军'] },
  { id: 'n19', title: '2025年世界田径锦标赛落户中国 多项筹备工作启动', category: '体育', summary: '世界田径锦标赛首次在中国举办，将有力推动田径运动在亚洲的普及和发展。', content: '国际田联正式确认2025年世界田径锦标赛将于8月在杭州奥体中心举行，这是该赛事首次在中国大陆举办。目前各项筹备工作已全面启动，主体育场的改造升级工程预计于4月底完工。赛事共设49个项目，预计将有来自200多个国家和地区的超过2500名运动员参赛。组委会表示将充分利用杭州亚运会的办赛经验，为全球观众呈现一届精彩绝伦的田径盛会。', source: '新华社', date: '2025-03-09', hot_score: 8500, emoji: '🏃', readTime: 4, tags: ['田径', '世锦赛', '杭州'] },
  { id: 'n20', title: '电子竞技正式纳入亚运会正式比赛项目', category: '体育', summary: '国际奥委会和亚奥理事会确认电子竞技作为正式奖牌项目纳入亚运会，电竞产业迎来里程碑。', content: '亚奥理事会正式宣布，电子竞技将成为下一届亚运会的正式比赛项目，设6个小项，共产生18枚奖牌。入选项目包括《英雄联盟》《王者荣耀》《和平精英》等在全球具有广泛影响力的游戏。这一决定标志着电子竞技作为一项专业体育运动获得了国际主流体育组织的认可。中国电竞产业协会表示，这将进一步推动电竞职业化、标准化发展，预计未来两年中国电竞产业规模将突破2000亿元。', source: '电竞之家', date: '2025-03-07', hot_score: 9000, emoji: '🎮', readTime: 4, tags: ['电竞', '亚运会', '体育'] },

  // 健康 (3)
  { id: 'n21', title: '国产mRNA疫苗获批上市 针对多种变异株有效', category: '健康', summary: '我国自主研发的mRNA疫苗正式获批，在对抗新冠病毒变异株方面展现出优异保护效力。', content: '国家药监局批准了我国首款自主研发的mRNA新冠疫苗"瑞必康"上市。临床试验数据显示，该疫苗对当前流行的多种新冠病毒变异株（包括JN.1、KP.2等）的保护效力达到85.6%，且安全性良好，不良反应发生率与已上市的mRNA疫苗相当。该疫苗可在2-8°C条件下稳定保存6个月，极大降低了冷链运输成本。首批5000万剂疫苗已开始向全国各地配送，优先用于老年人、基础疾病患者等高风险人群的加强免疫。', source: '健康中国', date: '2025-03-11', hot_score: 9300, emoji: '💉', readTime: 5, tags: ['疫苗', 'mRNA', '健康'] },
  { id: 'n22', title: '研究发现：每天步行8000步可降低40%心血管风险', category: '健康', summary: '大规模队列研究证实了步行对心血管健康的显著益处，为公众健康管理提供了科学依据。', content: '北京大学公共卫生学院联合中国疾控中心发布了一项涉及12万人、跟踪时间长达8年的大规模队列研究结果。研究发现，每天步行8000步以上的人群，其心血管疾病发生风险较久坐少动人群降低40%，全因死亡率降低35%。研究还发现步行速度同样重要，快步走（每分钟100步以上）的受益效果更为显著。专家建议，利用通勤、午休等碎片化时间增加步行量，是提升整体健康水平最简单有效的方式之一。', source: '生命时报', date: '2025-03-09', hot_score: 8400, emoji: '🚶', readTime: 4, tags: ['运动', '心血管', '研究'] },
  { id: 'n23', title: '中医药现代化取得新突破 青蒿素衍生物获批治疗自身免疫疾病', category: '健康', summary: '基于传统中药青蒿素开发的创新药物在自身免疫疾病治疗中展现出显著疗效。', content: '由中国科学院上海药物研究所研发的青蒿素衍生物新药"蒿甲素"获得国家药监局批准，用于类风湿关节炎和系统性红斑狼疮的治疗。这是青蒿素发现以来，首次在抗疟领域之外的重大适应症获批。临床试验结果显示，蒿甲素在控制疾病活动度方面与传统免疫抑制剂效果相当，但副作用显著降低。这一成果是中医药现代化的重要里程碑，证明传统天然产物经过现代药物化学改造后，可以开发出治疗复杂疾病的新药。', source: '中国中医药报', date: '2025-03-06', hot_score: 8000, emoji: '🌿', readTime: 5, tags: ['中医药', '创新药', '自免疾病'] },

  // 教育 (3)
  { id: 'n24', title: '2025高考综合改革方案公布 新增AI素养考核', category: '教育', summary: '新高考改革方案将人工智能素养纳入综合素质评价，引导基础教育与时俱进。', content: '教育部正式发布《2025年普通高等学校招生全国统一考试综合改革实施方案》。方案明确，从今年起将人工智能素养纳入高中生综合素质评价体系，在信息技术科目中增加AI基础知识和应用能力考核内容。同时，新方案进一步优化了选科模式，实行"3+1+2"模式升级版，增加跨学科融合考试科目。英语考试将增加口语测试权重，听说能力考核占比提升至30%。改革旨在培养适应未来社会需求的复合型创新人才。', source: '教育部官网', date: '2025-03-10', hot_score: 9100, emoji: '📚', readTime: 5, tags: ['高考', '教育改革', 'AI'] },
  { id: 'n25', title: '全国中小学心理健康教育课程全面纳入必修课', category: '教育', summary: '教育部要求所有中小学将心理健康教育纳入必修课程，配备专职心理教师。', content: '教育部印发《关于加强和改进新时代中小学生心理健康教育工作的意见》，要求从2025年秋季学期起，全国所有中小学将心理健康教育纳入必修课程，每两周不少于1课时。意见要求每所中小学至少配备1名专职心理健康教育教师，学生规模超过1000人的学校需按1:800比例配足。同时要求建立学生心理健康档案，每学期至少开展一次心理普测。教育部还将开通全国统一的心理援助热线，为中小学生提供24小时专业心理支持。', source: '中国教育报', date: '2025-03-08', hot_score: 8800, emoji: '🧠', readTime: 4, tags: ['心理健康', '教育', '政策'] },
  { id: 'n26', title: '在线教育平台自律公约发布 规范AI辅导应用', category: '教育', summary: '针对AI教育产品的快速发展，行业自律公约明确了数据安全、内容审核等关键要求。', content: '中国在线教育行业协会联合多家头部平台发布了《在线教育AI应用自律公约》。公约明确了AI辅导工具在数据采集、内容生成、算法推荐等方面的规范要求，特别强调不得收集未成年人生物识别信息，AI生成的学习内容需经过专业教师审核。公约还要求平台在AI辅导功能中显著标注"AI生成"标识，避免学生产生认知混淆。目前已有超过80家在线教育企业签署该公约，覆盖了90%以上的在线教育用户。', source: '中国教育在线', date: '2025-03-04', hot_score: 7600, emoji: '💻', readTime: 4, tags: ['在线教育', 'AI', '行业规范'] },

  // 国际 (3)
  { id: 'n27', title: '联合国气候变化大会达成新减排协议 190国签署承诺', category: '国际', summary: '经过两周紧张谈判，190个国家达成新的全球减排协议，设定了更具雄心的2035年目标。', content: '在日内瓦举行的联合国气候变化框架公约第32次缔约方大会经过14天艰苦谈判，最终达成《日内瓦气候协议》。190个缔约方承诺到2035年将全球温室气体排放量在2019年基础上减少60%，到2050年实现碳中和。协议还设立了每年1000亿美元的气候基金，用于支持发展中国家绿色转型。中国代表团在协议中承诺，到2030年实现碳达峰，到2035年非化石能源消费占比达到30%以上。', source: '路透社', date: '2025-03-12', hot_score: 8700, emoji: '🌍', readTime: 6, tags: ['气候', '联合国', '环保'] },
  { id: 'n28', title: '全球首个商业太空酒店成功发射 2026年正式运营', category: '国际', summary: '太空旅游进入新纪元，商业太空酒店的成功发射标志着轨道级太空旅游常态化迈出关键一步。', content: '美国太空公司Orbital Assembly在佛罗里达州肯尼迪航天中心成功发射了全球首个商业太空酒店模块"Voyager Station"。该酒店采用环形设计，直径约200米，可同时容纳400名住客。酒店配备人造重力系统（通过旋转产生相当于月球表面重力的引力）、全景穹顶观景台、零重力运动区等设施。首期100个套间的预售已在发射前全部售罄，单周价格为350万美元。预计2026年第三季度正式开门迎客。', source: 'BBC News', date: '2025-03-10', hot_score: 9600, emoji: '🚀', readTime: 5, tags: ['太空旅游', '商业航天', '创新'] },
  { id: 'n29', title: '欧盟通过全球首部人工智能治理法案', category: '国际', summary: '欧盟AI法案作为全球首部全面监管人工智能的法律，为AI治理树立了国际标杆。', content: '欧洲议会以压倒性多数通过了《人工智能治理法案》，这是全球首部全面规范人工智能开发和应用的法律。法案根据风险等级将AI应用分为四类：不可接受风险（禁止）、高风险（严格监管）、有限风险（透明度义务）和最低风险（无额外义务）。被禁止的AI应用包括社会信用评分、实时人脸识别等。高风险AI系统（如医疗诊断、招聘筛选）需进行合规评估并获得CE认证后方可上市。违反规定的企业最高可被处以全球年营业额7%的罚款。', source: '欧洲时报', date: '2025-03-07', hot_score: 9200, emoji: '📜', readTime: 6, tags: ['AI治理', '欧盟', '立法'] },

  // 社会 (3)
  { id: 'n30', title: '全国老旧小区改造超额完成年度目标 惠及500万户居民', category: '社会', summary: '城镇老旧小区改造工程持续深入推进，不仅改善了居住环境，更增强了居民幸福感。', content: '住房和城乡建设部公布数据显示，今年全国老旧小区改造已开工改造5.8万个小区，超额完成年度目标，惠及居民约500万户。改造内容从基础的水电气暖管网更新、加装电梯，拓展到社区养老托幼设施建设、智慧安防系统安装、绿色节能改造等综合提升。其中，加装电梯完成2.3万部，新增社区停车位45万个，新增养老托幼服务设施6200处。居民满意度调查显示，改造后的小区居民满意度达到92.6%。', source: '中国建设报', date: '2025-03-11', hot_score: 8200, emoji: '🏘️', readTime: 4, tags: ['民生', '旧改', '社区'] },
  { id: 'n31', title: '快递行业全面推行电子面单 每年减少纸张消耗超20万吨', category: '社会', summary: '中国快递行业完成全面数字化转型，电子面单使用率达到100%，节能减排效果显著。', content: '国家邮政局宣布，全国快递行业已全面推行电子面单，传统纸质面单正式退出历史舞台。据测算，电子面单的全面普及每年可减少纸张消耗超过20万吨，相当于少砍伐树木约350万棵。同时，电子面单的自动分拣效率较人工分拣提升5倍，快递分拣错误率从原来的3%降至0.1%以下。配合智能快递柜和无人配送车的推广应用，行业整体运营效率得到显著提升。2024年全国快递业务量突破1500亿件，继续保持全球第一。', source: '人民日报', date: '2025-03-06', hot_score: 7900, emoji: '📦', readTime: 3, tags: ['快递', '数字化', '环保'] },
  { id: 'n32', title: '全国养老服务体系建设提速 社区养老服务站覆盖率达95%', category: '社会', summary: '应对人口老龄化，我国养老服务体系建设取得显著进展，「十五分钟养老服务圈」基本成型。', content: '民政部发布《中国养老服务体系建设年度报告》。报告显示，全国社区养老服务站和设施数量已达38万个，城市社区覆盖率达到95%，农村社区覆盖率达到82%，「十五分钟养老服务圈」基本成型。全年新增养老床位120万张，总量突破1000万张。智慧养老服务平台在200多个城市上线运行，为老年人提供紧急呼叫、健康监测、生活帮助等一站式服务。长期护理保险制度试点已扩展至49个城市，覆盖参保人数超过1.5亿人。', source: '中国社会报', date: '2025-03-03', hot_score: 7700, emoji: '👴', readTime: 5, tags: ['养老', '民生', '社区服务'] },

  // 法治 (2)
  { id: 'n33', title: '《数据安全法》修订草案公布 强化个人信息保护', category: '法治', summary: '数据安全法修订草案进一步强化了个人信息保护力度，对违规行为设定了更严厉的处罚措施。', content: '全国人大常委会公布了《数据安全法（修订草案）》并向社会公开征求意见。修订草案进一步细化了个人信息保护规则，明确禁止大数据杀熟、算法歧视等行为。草案规定，利用用户数据进行自动化决策时，必须向用户提供拒绝选项和解释权。对于严重违规的企业，最高罚款上限从5000万元提升至上一年度营业额的5%或5000万元取高者。草案还增设了数据安全官制度，要求数据处理者配备专职数据安全负责人。', source: '法制日报', date: '2025-03-10', hot_score: 8600, emoji: '⚖️', readTime: 5, tags: ['数据安全', '立法', '个人信息'] },
  { id: 'n34', title: '全国首例AI侵权案宣判 确立AI生成内容著作权规则', category: '法治', summary: '该案明确了AI生成内容在何种条件下可以获得著作权保护，为行业发展提供了法律指引。', content: '北京知识产权法院对全国首例AI生成内容著作权侵权案作出终审判决。法院认定，当人类在使用AI辅助创作过程中进行了实质性的智力投入（包括提示词设计、生成结果的筛选和修改等），所生成的内容可以作为著作权法意义上的"作品"获得保护。本案中，原告使用AI绘画工具生成的图片被被告未经授权使用于商业宣传，法院判定被告构成侵权，需赔偿原告经济损失及合理开支共计8万元。该判决为AI生成内容的知识产权保护提供了重要司法参考。', source: '人民法院报', date: '2025-03-05', hot_score: 9000, emoji: '⚖️', readTime: 5, tags: ['AI', '著作权', '司法判例'] }
]

// ==================== Computed ====================
const filteredLocalNews = computed(() => {
  let list = [...localNewsDatabase]
  if (activeCategory.value) {
    list = list.filter(n => n.category === activeCategory.value)
  }
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    list = list.filter(n =>
      n.title.toLowerCase().includes(q) ||
      n.summary.toLowerCase().includes(q) ||
      n.content.toLowerCase().includes(q) ||
      (n.tags && n.tags.some(t => t.toLowerCase().includes(q)))
    )
  }
  return list
})

const displayedList = computed(() => {
  return newsList.value.length > 0 ? newsList.value : filteredLocalNews.value.slice(0, currentPage.value * pageSize.value)
})

const featuredNews = computed(() => {
  const list = filteredLocalNews.value
  return list.length > 0 ? list.reduce((a, b) => (a.hot_score > b.hot_score ? a : b)) : null
})

const searchSuggestions = computed(() => {
  if (!searchQuery.value) return []
  const q = searchQuery.value.toLowerCase()
  const titles = localNewsDatabase
    .filter(n => n.title.toLowerCase().includes(q))
    .map(n => n.title)
  return [...new Set(titles)].slice(0, 5)
})

const relatedNews = computed(() => {
  if (!detailNews.value) return []
  return localNewsDatabase
    .filter(n => n.category === detailNews.value.category && n.id !== detailNews.value.id)
    .slice(0, 3)
})

// ==================== Lifecycle ====================
onMounted(() => {
  fetchCategories()
  fetchTrending()
  fetchNews()
})

// ==================== API Methods ====================
async function fetchNews(params = {}) {
  loading.value = true
  try {
    const queryParams = {
      page: currentPage.value,
      page_size: pageSize.value,
      ...params
    }
    if (activeCategory.value) queryParams.category = activeCategory.value
    if (searchQuery.value) queryParams.keyword = searchQuery.value

    const res = await newsAPI.getNews(queryParams)
    const data = res.data
    const items = data.items || data.records || data.data || data.list || []
    const total = data.total || data.total_count || data.count || 0

    if (currentPage.value === 1) newsList.value = items
    else newsList.value = [...newsList.value, ...items]
    totalCount.value = total
    hasMore.value = items.length >= pageSize.value && newsList.value.length < total
    emit('news-count', newsList.value.length)
  } catch (err) {
    console.error('获取新闻失败:', err)
    if (currentPage.value === 1) newsList.value = []
  } finally {
    loading.value = false
  }
}

async function fetchTrending() {
  try {
    const res = await newsAPI.getTrending()
    const data = res.data
    trendingList.value = data.items || data.records || data.data || data.list || data.trending || data.hot || []
    if (trendingList.value.length === 0) {
      trendingList.value = localNewsDatabase.filter(n => n.hot_score > 8000).slice(0, 10)
    }
  } catch (err) {
    console.error('获取热门新闻失败:', err)
    trendingList.value = localNewsDatabase.filter(n => n.hot_score > 8000).slice(0, 10)
  }
}

async function fetchCategories() {
  try {
    const res = await newsAPI.getCategories()
    const data = res.data
    if (data && data.length > 0) {
      const serverCats = data.map(c => typeof c === 'string' ? { key: c, label: c, icon: getCategoryIcon(c) } : c)
      const existingKeys = new Set(categories.value.map(c => c.key))
      serverCats.forEach(c => {
        if (!existingKeys.has(c.key)) {
          categories.value.push(c)
          existingKeys.add(c.key)
        }
      })
    }
  } catch (err) {
    console.error('获取分类失败:', err)
  }
}

// ==================== Interaction ====================
function switchCategory(category) {
  if (activeCategory.value === category) return
  activeCategory.value = category
  currentPage.value = 1
  newsList.value = []
  emit('category-change', category)
  if (newsAPI) fetchNews().catch(() => {})
}

function onSearchInput() {
  clearTimeout(searchTimer.value)
  searchTimer.value = setTimeout(() => {
    currentPage.value = 1
    newsList.value = []
  }, 400)
}

function clearSearch() {
  searchQuery.value = ''
  currentPage.value = 1
  newsList.value = []
}

function selectSuggestion(s) {
  searchQuery.value = s
  currentPage.value = 1
  newsList.value = []
}

async function refreshData() {
  if (isRefreshing.value) return
  isRefreshing.value = true
  currentPage.value = 1
  newsList.value = []
  try {
    await Promise.all([fetchNews(), fetchTrending()])
  } catch (err) {
    console.error('刷新失败:', err)
  }
  setTimeout(() => { isRefreshing.value = false }, 600)
}

function loadMore() {
  if (loadingMore.value || !hasMore.value) return
  currentPage.value += 1
  if (newsList.value.length === 0) {
    return
  }
  loadingMore.value = true
  fetchNews().finally(() => { loadingMore.value = false })
}

function openDetail(news) {
  detailNews.value = news
  detailVisible.value = true
  document.body.style.overflow = 'hidden'
}

function closeDetail() {
  detailVisible.value = false
  detailNews.value = null
  document.body.style.overflow = ''
}

function switchToNews(news) {
  closeDetail()
  nextTick(() => { openDetail(news) })
}

// ==================== Utility ====================
function getCategoryGradient(category) {
  const map = {
    '时事要闻': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    '科技': 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    '财经': 'linear-gradient(135deg, #f6d365 0%, #fda085 100%)',
    '娱乐': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    '体育': 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    '健康': 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
    '教育': 'linear-gradient(135deg, #a8c0ff 0%, #3f2b96 100%)',
    '国际': 'linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)',
    '社会': 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)',
    '法治': 'linear-gradient(135deg, #c31432 0%, #240b36 100%)'
  }
  return map[category] || 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
}

function getCategoryEmoji(category) {
  const map = {
    '时事要闻': '🌐', '科技': '💻', '财经': '💰', '娱乐': '🎬',
    '体育': '⚽', '健康': '🏥', '教育': '📚', '国际': '🌍',
    '社会': '🏙️', '法治': '⚖️'
  }
  return map[category] || '📰'
}

function getCategoryIcon(cat) {
  return getCategoryEmoji(cat)
}

function formatHotScore(score) {
  if (!score) return '0'
  if (score >= 10000) return (score / 10000).toFixed(1) + '万'
  if (score >= 1000) return (score / 1000).toFixed(1) + 'k'
  return score.toString()
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return dateStr
  const now = new Date()
  const diff = now - d
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return days + '天前'
  return `${d.getMonth() + 1}月${d.getDate()}日`
}

function truncateText(text, max) {
  if (!text) return ''
  return text.length > max ? text.slice(0, max) + '...' : text
}

function renderContent(html) {
  if (!html) return ''
  return html.replace(/\n/g, '<br>').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
}
</script>

<style scoped>
.news-feed {
  font-family: var(--font-family);
  color: var(--text-primary);
  user-select: none;
}

/* ==================== Featured Hero ==================== */
.featured-hero {
  position: relative;
  border-radius: var(--border-radius-lg);
  overflow: hidden;
  cursor: pointer;
  margin-bottom: 20px;
  min-height: 240px;
  transition: all var(--transition-normal);
}
.featured-hero:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.3);
}
.hero-overlay {
  position: absolute;
  inset: 0;
  opacity: 0.85;
}
.hero-content {
  position: relative;
  z-index: 1;
  padding: 32px 28px;
  color: #fff;
}
.hero-emoji {
  font-size: 2.8rem;
  margin-bottom: 12px;
  filter: drop-shadow(0 4px 12px rgba(0,0,0,0.2));
}
.hero-category-tag {
  display: inline-block;
  padding: 4px 14px;
  background: rgba(255,255,255,0.2);
  backdrop-filter: blur(8px);
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 1px;
  margin-bottom: 12px;
}
.hero-title {
  font-size: 1.6rem;
  font-weight: 700;
  margin: 0 0 10px;
  line-height: 1.3;
  text-shadow: 0 2px 8px rgba(0,0,0,0.15);
}
.hero-summary {
  font-size: 0.9rem;
  opacity: 0.9;
  margin: 0 0 16px;
  line-height: 1.5;
  max-width: 80%;
}
.hero-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.78rem;
  opacity: 0.8;
  flex-wrap: wrap;
}
.hero-divider { opacity: 0.4; }
.hero-badge {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 6px 16px;
  background: rgba(255,255,255,0.2);
  backdrop-filter: blur(8px);
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
  animation: badgePulse 2s ease-in-out infinite;
}

/* ==================== Trending Section ==================== */
.trending-section {
  background: var(--bg-glass);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 12px 18px;
  margin-bottom: 16px;
}
.trending-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.trending-icon { font-size: 1.1rem; }
.trending-label { font-size: 0.85rem; font-weight: 600; color: var(--text-primary); }
.trending-badge {
  font-size: 0.65rem;
  padding: 2px 8px;
  border-radius: 8px;
  background: #ff4757;
  color: #fff;
  font-weight: 700;
  letter-spacing: 1px;
  animation: badgePulse 1.5s ease-in-out infinite;
}
.trending-scroll {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding-bottom: 4px;
  scrollbar-width: thin;
  scrollbar-color: var(--border-color) transparent;
}
.trending-scroll::-webkit-scrollbar { height: 3px; }
.trending-scroll::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 4px; }
.trending-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: all var(--transition-fast);
  animation: fadeInUp 0.4s ease both;
}
.trending-item:hover {
  border-color: var(--emotion-primary);
  transform: translateY(-2px);
  box-shadow: var(--shadow-sm);
}
.trending-rank {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  font-weight: 700;
  background: var(--border-color);
  color: var(--text-muted);
  flex-shrink: 0;
}
.rank-1 { background: linear-gradient(135deg, #f6d365, #fda085); color: #fff; }
.rank-2 { background: linear-gradient(135deg, #a8c0ff, #3f2b96); color: #fff; }
.rank-3 { background: linear-gradient(135deg, #43e97b, #38f9d7); color: #fff; }
.trending-title { font-size: 0.82rem; font-weight: 500; color: var(--text-primary); }
.trending-hot { font-size: 0.72rem; color: #ff6b6b; font-weight: 600; }

/* ==================== Toolbar ==================== */
.feed-toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 14px;
}
.search-bar {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  background: var(--bg-glass);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-xl);
  transition: all var(--transition-fast);
  position: relative;
}
.search-bar:focus-within {
  border-color: var(--emotion-primary);
  box-shadow: 0 0 0 3px var(--emotion-glow);
}
.search-icon { opacity: 0.4; flex-shrink: 0; }
.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  color: var(--text-primary);
  font-size: 0.85rem;
  font-family: var(--font-family);
}
.search-input::placeholder { color: var(--text-muted); }
.search-clear {
  border: none;
  background: var(--border-color);
  color: var(--text-muted);
  width: 22px;
  height: 22px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  transition: all var(--transition-fast);
}
.search-clear:hover { background: var(--text-muted); color: var(--bg-primary); }
.search-suggestions {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-lg);
  z-index: 50;
  overflow: hidden;
}
.suggestion-item {
  padding: 10px 16px;
  cursor: pointer;
  font-size: 0.82rem;
  color: var(--text-secondary);
  transition: background var(--transition-fast);
}
.suggestion-item:hover { background: var(--emotion-glow); color: var(--emotion-primary); }
.refresh-btn {
  width: 42px;
  height: 42px;
  border: 1px solid var(--border-color);
  border-radius: 50%;
  background: var(--bg-glass);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  flex-shrink: 0;
}
.refresh-btn:hover { border-color: var(--emotion-primary); color: var(--emotion-primary); }
.refresh-btn.refreshing svg { animation: spin 0.6s linear infinite; }

/* ==================== Category Tabs ==================== */
.category-tabs {
  display: flex;
  gap: 6px;
  margin-bottom: 18px;
  overflow-x: auto;
  padding-bottom: 4px;
  scrollbar-width: none;
}
.category-tabs::-webkit-scrollbar { display: none; }
.cat-tab {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 8px 16px;
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-xl);
  background: var(--bg-glass);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
  font-size: 0.82rem;
  font-family: var(--font-family);
  white-space: nowrap;
  flex-shrink: 0;
}
.cat-tab:hover {
  border-color: var(--emotion-primary);
  color: var(--emotion-primary);
  background: var(--emotion-glow);
}
.cat-tab.active {
  background: var(--emotion-gradient);
  color: var(--text-on-primary);
  border-color: transparent;
  box-shadow: 0 4px 15px var(--emotion-shadow);
}
.cat-icon { font-size: 0.95rem; }

/* ==================== Skeleton ==================== */
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
}
.skeleton-card {
  display: flex;
  gap: 14px;
  padding: 18px;
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  animation: skeletonPulse 1.5s ease-in-out infinite;
}
.skeleton-emoji { width: 48px; height: 48px; border-radius: var(--border-radius-md); background: var(--border-color); flex-shrink: 0; }
.skeleton-body { flex: 1; display: flex; flex-direction: column; gap: 8px; }
.skeleton-line { height: 12px; border-radius: 6px; background: var(--border-color); }
.skeleton-line.w-20 { width: 20%; }
.skeleton-line.w-25 { width: 25%; }
.skeleton-line.w-40 { width: 40%; }
.skeleton-line.w-50 { width: 50%; }
.skeleton-line.w-60 { width: 60%; }
.skeleton-line.w-70 { width: 70%; }
.skeleton-line.w-80 { width: 80%; }
.skeleton-line.w-90 { width: 90%; }
.skeleton-line-group { display: flex; gap: 12px; margin-top: 4px; }

/* ==================== News Grid ==================== */
.news-grid-inner {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 14px;
}
.news-grid { min-height: 200px; }
.news-card {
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
}
.news-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--emotion-primary);
}
.news-card:hover .card-glow {
  opacity: 0.15;
  transform: scale(1.2);
}
.card-glass-bg {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  opacity: 0.04;
  pointer-events: none;
}
.card-glow {
  position: absolute;
  top: -50%; right: -50%;
  width: 100%; height: 100%;
  border-radius: 50%;
  opacity: 0;
  pointer-events: none;
  transition: all 0.6s ease;
  filter: blur(40px);
}
.card-content {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 14px;
  padding: 18px;
}
.card-emoji {
  width: 48px;
  height: 48px;
  border-radius: var(--border-radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}
.card-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
.card-category-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.card-cat-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 0.65rem;
  font-weight: 600;
  color: #fff;
  letter-spacing: 0.5px;
}
.card-readtime-badge {
  font-size: 0.65rem;
  color: var(--text-muted);
}
.card-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin: 0;
}
.card-summary {
  font-size: 0.8rem;
  color: var(--text-muted);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin: 0;
}
.card-tags { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 2px; }
.card-tag {
  font-size: 0.65rem;
  padding: 2px 8px;
  border-radius: 10px;
  background: var(--emotion-glow);
  color: var(--emotion-primary);
  font-weight: 500;
}
.card-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: auto;
  padding-top: 6px;
  flex-wrap: wrap;
}
.card-source { font-size: 0.7rem; color: var(--text-muted); display: flex; align-items: center; }
.card-date { font-size: 0.7rem; color: var(--text-muted); }
.card-hot { font-size: 0.7rem; color: #ff6b6b; margin-left: auto; font-weight: 500; }

/* ==================== Empty State ==================== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}
.empty-icon { font-size: 3rem; margin-bottom: 16px; opacity: 0.5; }
.empty-text { font-size: 1rem; color: var(--text-muted); margin-bottom: 16px; }
.empty-retry {
  padding: 8px 24px;
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-xl);
  background: var(--bg-glass);
  backdrop-filter: blur(12px);
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--text-secondary);
  transition: all var(--transition-fast);
  font-family: var(--font-family);
}
.empty-retry:hover {
  background: var(--emotion-gradient);
  color: var(--text-on-primary);
  border-color: transparent;
  box-shadow: 0 4px 15px var(--emotion-shadow);
}

/* ==================== Pagination ==================== */
.pagination-area {
  margin-top: 24px;
  display: flex;
  justify-content: center;
}
.load-more-wrapper { text-align: center; }
.load-more-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 36px;
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-xl);
  background: var(--bg-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--text-secondary);
  font-family: var(--font-family);
  transition: all var(--transition-normal);
}
.load-more-btn:hover {
  border-color: var(--emotion-primary);
  color: var(--emotion-primary);
  background: var(--bg-card);
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}
.load-more-btn.loading { cursor: not-allowed; opacity: 0.7; }
.load-more-spinner {
  width: 14px; height: 14px;
  border: 2px solid var(--border-color);
  border-top-color: var(--emotion-primary);
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}
.no-more {
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-muted);
  font-size: 0.8rem;
}
.no-more-line { flex: 1; height: 1px; background: var(--border-color); min-width: 40px; }
.no-more-text { white-space: nowrap; }

/* ==================== Detail Modal ==================== */
.news-modal-overlay {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 20px;
}
.news-modal {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  max-width: 640px;
  width: 100%;
  max-height: 85vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-lg);
  animation: modalSlideUp 0.35s ease both;
}
.modal-header {
  position: relative;
  padding: 28px 28px 20px;
  text-align: center;
  flex-shrink: 0;
}
.modal-emoji { font-size: 2.5rem; margin-bottom: 10px; }
.modal-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: #fff;
  margin: 0 0 10px;
  line-height: 1.4;
  text-shadow: 0 1px 3px rgba(0,0,0,0.15);
}
.modal-meta {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 0.78rem;
  color: rgba(255,255,255,0.85);
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.modal-divider { opacity: 0.4; }
.modal-category-badge {
  display: inline-block;
  padding: 4px 14px;
  border-radius: var(--border-radius-xl);
  background: rgba(255,255,255,0.15);
  color: #fff;
  font-size: 0.72rem;
  font-weight: 500;
}
.modal-close {
  position: absolute;
  top: 14px; right: 14px;
  width: 32px; height: 32px;
  border: none;
  border-radius: 50%;
  background: rgba(255,255,255,0.15);
  backdrop-filter: blur(8px);
  cursor: pointer;
  color: #fff;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
}
.modal-close:hover { background: rgba(255,255,255,0.3); transform: rotate(90deg); }
.modal-body {
  padding: 22px 28px 28px;
  overflow-y: auto;
  flex: 1;
  scrollbar-width: thin;
  scrollbar-color: var(--border-color) transparent;
}
.modal-body::-webkit-scrollbar { width: 4px; }
.modal-body::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 4px; }
.modal-content {
  font-size: 0.92rem;
  line-height: 1.8;
  color: var(--text-secondary);
}
.modal-content p { margin-bottom: 12px; }
.modal-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}
.modal-tag {
  font-size: 0.75rem;
  color: var(--emotion-primary);
  background: var(--emotion-glow);
  padding: 3px 10px;
  border-radius: 12px;
  font-weight: 500;
}
.modal-source-link {
  margin-top: 18px;
  text-align: right;
}
.modal-source-link a {
  font-size: 0.85rem;
  color: var(--emotion-primary);
  text-decoration: none;
  font-weight: 500;
  transition: all var(--transition-fast);
}
.modal-source-link a:hover { color: var(--emotion-secondary); text-decoration: underline; }

/* Related News */
.related-news-section {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}
.related-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px;
}
.related-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.related-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  border-radius: var(--border-radius-sm);
  background: var(--bg-glass);
  cursor: pointer;
  transition: all var(--transition-fast);
}
.related-item:hover {
  background: var(--emotion-glow);
  transform: translateX(4px);
}
.related-emoji { font-size: 1.4rem; flex-shrink: 0; }
.related-text { flex: 1; min-width: 0; }
.related-name {
  display: block;
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.related-meta {
  font-size: 0.7rem;
  color: var(--text-muted);
}

/* ==================== Transitions ==================== */
.card-enter-active { animation: fadeInUp 0.5s ease both; }
.card-leave-active { animation: fadeOutDown 0.3s ease both; }
.card-move { transition: transform 0.4s ease; }

.modal-enter-active { transition: all 0.3s ease; }
.modal-enter-active .news-modal { animation: modalSlideUp 0.35s ease both; }
.modal-leave-active { transition: all 0.25s ease; }
.modal-leave-active .news-modal { animation: modalSlideDown 0.25s ease both; }
.modal-enter-from, .modal-leave-to { opacity: 0; }

/* ==================== Keyframes ==================== */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px) scale(0.97); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes fadeOutDown {
  from { opacity: 1; transform: translateY(0) scale(1); }
  to { opacity: 0; transform: translateY(12px) scale(0.97); }
}
@keyframes modalSlideUp {
  from { opacity: 0; transform: translateY(40px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes modalSlideDown {
  from { opacity: 1; transform: translateY(0) scale(1); }
  to { opacity: 0; transform: translateY(30px) scale(0.95); }
}
@keyframes skeletonPulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
@keyframes badgePulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

/* ==================== Responsive ==================== */
@media (max-width: 1200px) {
  .news-grid-inner { grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
}
@media (max-width: 768px) {
  .news-grid-inner { grid-template-columns: 1fr; }
  .news-card .card-content { padding: 14px; }
  .category-tabs { gap: 4px; }
  .cat-tab { padding: 6px 12px; font-size: 0.75rem; }
  .trending-section { padding: 10px 14px; }
  .featured-hero { min-height: 200px; }
  .hero-content { padding: 24px 20px; }
  .hero-title { font-size: 1.3rem; }
  .hero-summary { max-width: 100%; }
  .modal-header { padding: 22px 18px 16px; }
  .modal-body { padding: 16px 18px 22px; }
  .modal-title { font-size: 1.1rem; }
  .news-modal { max-height: 90vh; }
}
@media (max-width: 480px) {
  .cat-label { display: none; }
  .cat-tab { padding: 6px 10px; }
  .card-emoji { width: 40px; height: 40px; font-size: 1.2rem; }
  .card-title { font-size: 0.88rem; }
}
</style>
