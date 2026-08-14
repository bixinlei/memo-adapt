<template>
  <div class="news-panel">
    <!-- 搜索栏 -->
    <div class="search-section">
      <div class="search-bar">
        <svg class="search-icon" viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
          <path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/>
        </svg>
        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          placeholder="搜索文章..."
        />
        <button v-if="searchQuery" class="search-clear" @click="searchQuery = ''">
          ✕
        </button>
      </div>
    </div>

    <!-- 情绪过滤芯片 -->
    <div class="filter-chips">
      <button
        :class="['chip', { active: activeEmotionFilter === '' }]"
        @click="activeEmotionFilter = ''"
      >
        全部
      </button>
      <button
        v-for="emotion in emotionFilters"
        :key="emotion"
        :class="['chip', { active: activeEmotionFilter === emotion }]"
        @click="activeEmotionFilter = emotion"
      >
        {{ emotion }}
      </button>
    </div>

    <!-- 分类标签页 -->
    <div class="category-tabs">
      <button
        v-for="cat in categories"
        :key="cat.key"
        :class="['cat-tab', { active: activeCategory === cat.key }]"
        @click="activeCategory = cat.key"
      >
        <span class="cat-icon">{{ cat.icon }}</span>
        <span class="cat-label">{{ cat.label }}</span>
        <span class="cat-count">{{ filteredByCategory(cat.key).length }}</span>
      </button>
    </div>

    <!-- 加载骨架动画 -->
    <div v-if="loading" class="skeleton-grid">
      <div v-for="n in 6" :key="n" class="skeleton-card">
        <div class="skeleton-line w-60"></div>
        <div class="skeleton-line w-40"></div>
        <div class="skeleton-line w-80"></div>
        <div class="skeleton-line w-50"></div>
        <div class="skeleton-line-group">
          <div class="skeleton-line w-20"></div>
          <div class="skeleton-line w-20"></div>
        </div>
      </div>
    </div>

    <!-- 文章网格 -->
    <div v-else class="articles-grid">
      <div
        v-for="article in filteredArticles"
        :key="article.id"
        class="article-card"
        @click="openArticle(article)"
      >
        <div class="card-gradient-bg" :style="{ background: getCategoryGradient(article.category) }"></div>
        <div class="card-content">
          <div class="card-category">{{ article.category }}</div>
          <h3 class="card-title">{{ article.title }}</h3>
          <p class="card-summary">{{ article.summary }}</p>
          <div class="card-tags">
            <span
              v-for="tag in article.emotionTags"
              :key="tag"
              class="card-tag"
            >
              {{ tag }}
            </span>
          </div>
          <div class="card-footer">
            <span class="card-source">{{ article.source }}</span>
            <span class="card-date">{{ article.date }}</span>
            <span class="card-readtime">{{ article.readTime }} 分钟</span>
          </div>
        </div>
      </div>

      <div v-if="filteredArticles.length === 0" class="empty-state">
        <div class="empty-icon">📭</div>
        <p>没有找到相关文章</p>
      </div>
    </div>

    <!-- 文章详情对话框 -->
    <Teleport to="body">
      <div v-if="selectedArticle" class="article-dialog-overlay" @click.self="closeArticle">
        <div class="article-dialog">
          <button class="dialog-close" @click="closeArticle">✕</button>
          <div class="dialog-header" :style="{ background: getCategoryGradient(selectedArticle.category) }">
            <span class="dialog-category">{{ selectedArticle.category }}</span>
            <h2 class="dialog-title">{{ selectedArticle.title }}</h2>
            <div class="dialog-meta">
              <span>{{ selectedArticle.source }}</span>
              <span class="meta-dot">·</span>
              <span>{{ selectedArticle.date }}</span>
              <span class="meta-dot">·</span>
              <span>{{ selectedArticle.readTime }} 分钟阅读</span>
            </div>
            <div class="dialog-tags">
              <span v-for="tag in selectedArticle.emotionTags" :key="tag" class="dialog-tag">
                {{ tag }}
              </span>
            </div>
          </div>
          <div class="dialog-body">
            <p class="dialog-content-text">{{ selectedArticle.content }}</p>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'

export default {
  name: 'NewsPanel',
  props: {
    emotion: {
      type: String,
      default: 'neutral'
    }
  },
  setup() {
    // ============ 分类 ============
    const categories = [
      { key: 'hot', label: '热门推荐', icon: '🔥' },
      { key: 'healing', label: '情绪疗愈', icon: '🌿' },
      { key: 'psychology', label: '心理知识', icon: '🧠' }
    ]

    const emotionFilters = ['快乐', '平静', '伤感', '焦虑', '愤怒', '恐惧']

    const activeCategory = ref('hot')
    const activeEmotionFilter = ref('')
    const searchQuery = ref('')
    const loading = ref(true)
    const selectedArticle = ref(null)

    // ============ 模拟加载 ============
    onMounted(() => {
      setTimeout(() => {
        loading.value = false
      }, 1200)
    })

    // ============ 文章数据 ============
    const articles = [
      {
        id: 1,
        title: '情绪管理技巧：如何应对日常压力',
        category: 'hot',
        summary: '学会识别和调节自己的情绪，掌握实用的压力管理方法，让生活更加从容。',
        content: '在快节奏的现代生活中，压力无处不在。情绪管理不是压抑情绪，而是学会识别、接纳并适当地表达情绪。\n\n首先，培养自我觉察能力。每天花5分钟进行情绪检查，问问自己："我现在感觉如何？"给情绪命名是管理的第一步。\n\n其次，建立情绪缓冲机制。当你感到愤怒或焦虑时，试试"4-7-8呼吸法"：吸气4秒，屏息7秒，呼气8秒。这个简单的技巧能在90秒内平复神经系统。\n\n第三，创建情绪支持系统。找到可以倾诉的朋友、家人或专业心理咨询师。研究表明，社会支持是缓解压力最有效的因素之一。\n\n第四，实践认知重构。当负面想法出现时，问自己："这个想法是事实还是我的解读？有没有其他可能的解释？"\n\n最后，保持身体健康。规律运动、充足睡眠和均衡饮食是情绪稳定的基石。每周150分钟的中等强度运动可以显著改善情绪状态。',
        source: '心理学报',
        date: '2024-12-15',
        readTime: 6,
        emotionTags: ['焦虑', '平静']
      },
      {
        id: 2,
        title: '正念冥想入门指南：从零开始的内心平静之旅',
        category: 'healing',
        summary: '不需要任何基础，跟随这份指南开始你的正念冥想练习，找到内心的宁静。',
        content: '正念冥想（Mindfulness Meditation）是一种训练注意力和觉察力的练习，已有数千年的历史。\n\n**第一步：找到舒适的姿势**\n坐在椅子或垫子上，保持脊柱挺直但不僵硬。双手放在膝盖上，闭上眼睛或柔和地看向前方。\n\n**第二步：关注呼吸**\n将注意力自然地放在呼吸上，感受空气进入和离开身体的感觉。不需要改变呼吸方式，只是观察。\n\n**第三步：接纳走神**\n思绪飘走是完全正常的。当你注意到走神时，只需温和地将注意力带回呼吸，不需要批评自己。\n\n**第四步：扩展觉察**\n逐渐将觉察从呼吸扩展到整个身体，再到周围的声音和感受。\n\n**练习建议：**\n从每天5分钟开始，逐步增加到20分钟。关键是坚持，而不是时长。使用冥想App如"潮汐"或"Now"可以帮助初学者。\n\n研究表明，持续8周的正念冥想可以降低焦虑水平30%，改善睡眠质量，并增加前额叶皮层的灰质密度。',
        source: '正念生活',
        date: '2024-12-10',
        readTime: 8,
        emotionTags: ['平静', '焦虑']
      },
      {
        id: 3,
        title: '改善睡眠质量的7个科学方法',
        category: 'hot',
        summary: '告别失眠困扰，用科学方法重建健康的睡眠习惯，让每个清晨都充满活力。',
        content: '睡眠是情绪健康的基础。以下是经过科学验证的改善睡眠方法：\n\n**1. 保持规律的作息**\n每天在同一时间上床和起床，即使是周末。这有助于稳定你的生物钟。\n\n**2. 打造睡眠环境**\n卧室内温度保持在18-22°C，使用遮光窗帘，减少噪音。投资一张好的床垫和枕头。\n\n**3. 限制蓝光暴露**\n睡前1小时停止使用手机、电脑和平板。蓝光会抑制褪黑素的分泌，影响入睡。\n\n**4. 建立睡前仪式**\n洗热水澡、阅读纸质书、做轻度拉伸或听舒缓音乐，这些活动能告诉大脑"该放松了"。\n\n**5. 注意饮食**\n避免睡前3小时进食大量食物，限制咖啡因（下午2点后不喝咖啡），减少酒精摄入。\n\n**6. 控制午睡**\n午睡不超过30分钟，且不要在下午3点之后午睡。\n\n**7. 管理思绪**\n如果躺在床上思绪纷飞，试试"思绪下载"：把担心的事情写在纸上，告诉自己明天再处理。',
        source: '健康时报',
        date: '2024-12-08',
        readTime: 7,
        emotionTags: ['平静', '焦虑']
      },
      {
        id: 4,
        title: '社交焦虑应对手册：在人群中做真实的自己',
        category: 'psychology',
        summary: '理解社交焦虑的来源，学习循序渐进的应对策略，在社交场合中找到舒适感。',
        content: '社交焦虑是许多人面临的挑战，但它是可以被克服的。\n\n**理解社交焦虑**\n社交焦虑源于对负面评价的恐惧。大脑中的杏仁核将社交场合视为潜在威胁，引发"战或逃"反应。\n\n**渐进式暴露法**\n从低焦虑情境开始，逐步挑战更困难的情境：\n1. 与熟悉的同事进行简短交谈\n2. 在小型会议中发表一个观点\n3. 参加有组织的社交活动\n4. 主动邀请朋友共进午餐\n\n**认知行为技巧**\n识别并挑战负面思维：\n- "大家都在看我" → "大多数人关注的是自己"\n- "我肯定会说错话" → "犯错是人之常情"\n- "他们觉得我很奇怪" → "我无法读心，这只是猜测"\n\n**自我关怀**\n对自己温柔一些。社交技能像肌肉一样需要锻炼，每一次尝试都是进步，无论结果如何。\n\n如果需要专业帮助，认知行为疗法（CBT）和团体治疗对社交焦虑非常有效。',
        source: '心理科学',
        date: '2024-12-05',
        readTime: 10,
        emotionTags: ['焦虑', '恐惧']
      },
      {
        id: 5,
        title: '自我成长路径：从认识自己到成为更好的自己',
        category: 'psychology',
        summary: '探索自我成长的五个阶段，找到属于你的成长节奏，活出更丰盈的人生。',
        content: '自我成长是一段持续终身的旅程，而非终点。以下是一个五阶段的成长框架：\n\n**第一阶段：自我觉察**\n认识自己的情绪模式、思维习惯和行为倾向。通过日记、冥想和反馈来加深对自己的了解。\n\n**第二阶段：接纳**\n接纳自己的不完美，包括弱点和阴影面。如卡尔·荣格所说："直到你让潜意识成为意识，它将指导你的生活，而你会称之为命运。"\n\n**第三阶段：学习与探索**\n持续学习新知识和技能。阅读、上课、旅行、尝试新爱好——这些都是成长的养分。\n\n**第四阶段：行动与突破**\n将所学付诸实践。舒适区之外才是成长发生的地方。设定小目标，逐步扩展自己的边界。\n\n**第五阶段：反思与整合**\n定期回顾自己的成长历程，整合经验与教训。庆祝每一个进步，无论大小。\n\n记住，成长不是线性的，它充满了起伏和反复。对自己保持耐心和慈悲。',
        source: '自我成长杂志',
        date: '2024-11-28',
        readTime: 9,
        emotionTags: ['平静', '快乐']
      },
      {
        id: 6,
        title: '职场心理健康：在高压环境中保护你的心灵',
        category: 'hot',
        summary: '职场压力已成为现代人心理问题的首要来源，学会在职场中维护心理健康边界。',
        content: '职场心理健康日益受到关注。以下是在工作中保护心理健康的实用策略：\n\n**设定工作边界**\n明确工作时间和个人时间的界限。下班后尽量不处理工作消息，给大脑真正的休息时间。\n\n**建立支持网络**\n在办公室中找到1-2位值得信赖的同事，可以分享工作中的压力和困惑。\n\n**管理工作负荷**\n学会说"不"或"我需要重新评估优先级"。使用时间管理方法如番茄工作法提高效率。\n\n**应对职场冲突**\n采用"非暴力沟通"方式：观察→感受→需要→请求。例如："当我收到这个临时任务（观察），我感到焦虑（感受），因为我需要更多时间准备（需要），我们能否调整一下截止日期？（请求）"\n\n**利用EAP服务**\n许多公司提供员工帮助计划（EAP），包含免费心理咨询。不要犹豫使用这些资源。\n\n**定期自我检查**\n每周回顾：我这个星期的工作压力水平如何？我有没有保留休息时间？我是否需要和上级沟通工作安排？',
        source: '职场心理学',
        date: '2024-11-25',
        readTime: 8,
        emotionTags: ['焦虑', '愤怒']
      },
      {
        id: 7,
        title: '亲密关系沟通：让爱在对话中流动',
        category: 'healing',
        summary: '学习有效的沟通技巧，化解亲密关系中的冲突，建立更深层的情感连接。',
        content: '良好的沟通是健康亲密关系的基石。以下是一些经过实践检验的沟通原则：\n\n**积极倾听**\n当伴侣说话时，放下手机，保持眼神接触。不只是听内容，还要感受对方的情绪。适当地点头和回应。\n\n**使用"我"陈述句**\n不说"你总是迟到"，而是说"当你迟到时，我感到不被重视"。前者是指责，后者是表达感受。\n\n**情绪暂停**\n当情绪激动时，约定一个暂停信号。"我需要15分钟冷静一下，然后我们再继续谈。"这不是逃避，而是成熟的处理方式。\n\n**表达欣赏**\n每天至少表达一次对伴侣的欣赏或感谢。关系专家约翰·戈特曼发现，健康关系的积极互动与消极互动比例是5:1。\n\n**定期情感交流**\n每周安排一次"关系会议"，聊聊最近的关系感受、需求和期待。这不是批评时间，而是连接时间。\n\n**接受差异**\n每个人有不同的爱语（肯定的言语、精心的时刻、礼物、服务行为、身体接触）。了解彼此的爱语，用对方能感受到的方式表达爱。',
        source: '关系心理学',
        date: '2024-11-20',
        readTime: 10,
        emotionTags: ['快乐', '平静']
      },
      {
        id: 8,
        title: '情绪日记写作指南：用文字梳理内心世界',
        category: 'healing',
        summary: '通过情绪日记记录和分析日常情绪变化，增强情绪觉察力，促进心理健康。',
        content: '情绪日记是一种强大的自我觉察工具，被心理学家广泛推荐。\n\n**为什么要写情绪日记？**\n1. 增强情绪觉察力\n2. 发现情绪模式\n3. 释放压抑的情绪\n4. 增进自我理解\n5. 追踪个人成长\n\n**怎么写情绪日记？**\n一个简单的框架——SBI（ Situation, Behavior, Impact）：\n\n**情境（Situation）：** 发生了什么？在什么时间、地点、和谁在一起？\n**行为（Behavior）：** 我的情绪反应是什么？我做了什么？\n**影响（Impact）：** 这个经历对我有什么影响？我学到了什么？\n\n**进阶技巧：**\n- 情绪强度量化（1-10分）\n- 记录身体感受（如胸口紧绷、胃部不适）\n- 写下自动出现的想法\n- 探索情绪背后的需求\n\n**坚持的小技巧：**\n- 每天固定时间写（睡前最佳）\n- 不追求完美，3-5分钟即可\n- 使用笔记本或App都可以\n- 定期回顾，寻找模式\n\n记住：情绪日记是为你自己而写，不需要修饰，不需要评判，只需要真实。',
        source: '心理自助',
        date: '2024-11-15',
        readTime: 7,
        emotionTags: ['平静', '伤感']
      },
      {
        id: 9,
        title: '运动与情绪：科学告诉你为什么运动让人快乐',
        category: 'psychology',
        summary: '运动是天然的抗抑郁药，了解运动如何重塑你的大脑，提升情绪和幸福感。',
        content: '运动对情绪的积极影响已被大量科学研究证实。\n\n**即时的情绪提升**\n运动后30分钟内，大脑会释放内啡肽、多巴胺和血清素，这些神经递质直接改善情绪。这就是"跑者高潮"的科学原理。\n\n**长期的大脑改变**\n规律运动可以：\n- 增加海马体体积（改善记忆和情绪调节）\n- 降低压力激素（皮质醇）水平\n- 促进神经可塑性\n- 改善睡眠质量\n\n**什么运动最有效？**\n- 有氧运动：跑步、游泳、骑行（每周3-5次，每次30分钟）\n- 瑜伽：结合身体运动和正念\n- 力量训练：提升自信和身体意象\n- 团体运动：增加社交连接\n\n**如何开始运动？**\n1. 选择你喜欢的运动形式\n2. 从每天10分钟开始\n3. 寻找运动伙伴增加责任感\n4. 记录运动后的情绪变化\n5. 不要和他人比较，关注自己的进步\n\n即使是一次20分钟的散步，也能显著改善情绪。关键不是强度，而是持续性。',
        source: '运动心理学',
        date: '2024-11-10',
        readTime: 8,
        emotionTags: ['快乐', '活力']
      },
      {
        id: 10,
        title: '饮食与心情：吃出好情绪的营养指南',
        category: 'hot',
        summary: '肠道被称为"第二大脑"，你的饮食选择直接影响情绪和心理健康。',
        content: '营养精神病学研究表明，饮食对情绪有深远影响。\n\n**促进好心情的食物：**\n\n1. **富含Omega-3的鱼类**（三文鱼、鲭鱼、沙丁鱼）\n   Omega-3脂肪酸能降低炎症反应，改善大脑功能，减少抑郁症状。\n\n2. **发酵食品**（酸奶、泡菜、味噌）\n   这些食物富含益生菌，维护肠道菌群健康。健康的肠道菌群与更好的情绪状态正相关。\n\n3. **复合碳水化合物**（全谷物、燕麦、糙米）\n   帮助稳定血糖，促进血清素产生。\n\n4. **富含色氨酸的食物**（香蕉、坚果、火鸡）\n   色氨酸是血清素的前体，血清素是调节情绪的神经递质。\n\n5. **深色绿叶蔬菜**（菠菜、羽衣甘蓝）\n   富含叶酸，叶酸不足与抑郁风险增加相关。\n\n**需要限制的食物：**\n- 高加工食品和添加糖\n- 过量咖啡因\n- 酒精\n- 反式脂肪\n\n**一个简单的情绪饮食计划：**\n早餐：燕麦 + 香蕉 + 坚果\n午餐：烤三文鱼 + 菠菜沙拉 + 藜麦\n晚餐：烤鸡 + 蒸蔬菜 + 糙米\n加餐：希腊酸奶 + 莓果',
        source: '营养与健康',
        date: '2024-11-05',
        readTime: 9,
        emotionTags: ['快乐', '活力']
      },
      {
        id: 11,
        title: '悲伤的积极力量：为何允许自己难过很重要',
        category: 'healing',
        summary: '悲伤不是需要被消除的负面情绪，而是人类情感光谱中不可或缺的治愈力量。',
        content: '在追求"积极心态"的时代，悲伤常常被视为需要被消除的情绪。但心理学研究表明，悲伤有其独特的价值。\n\n**悲伤的功能：**\n1. **信号功能**：悲伤告诉我们，我们在乎某件事或某个人，我们需要关注和照护。\n2. **减速功能**：悲伤会放慢我们的节奏，让我们有时间反思和整合经历。\n3. **连接功能**：表达悲伤会触发他人的同理心和支持，加深社会连接。\n4. **疗愈功能**：充分体验悲伤是心理愈合的必要过程。\n\n**如何健康地面对悲伤：**\n- 允许自己哭泣（泪水含有压力激素，哭泣是身体的排毒过程）\n- 给自己时间和空间去感受\n- 用创造性的方式表达悲伤（写作、绘画、音乐）\n- 寻求他人的陪伴而非解决方案\n- 理解悲伤不是永久的，它会来也会去\n\n正如心理学家卡尔·罗杰斯所说："当一个人被理解和接纳时，他就能开始改变。"允许悲伤存在，恰恰是走向真正快乐的必经之路。',
        source: '情感心理学',
        date: '2024-11-01',
        readTime: 7,
        emotionTags: ['伤感', '平静']
      },
      {
        id: 12,
        title: '愤怒管理：把怒火转化为建设性力量',
        category: 'psychology',
        summary: '愤怒本身不是问题，问题在于如何表达和处理。学会将愤怒转化为积极改变的动力。',
        content: '愤怒是一种自然的情绪，它可以成为推动改变的强大力量。\n\n**理解愤怒**\n愤怒通常是一种次级情绪，它下面往往隐藏着受伤、恐惧或无力感。找到愤怒之下的真正感受是关键。\n\n**建设性地表达愤怒：**\n\n**1. 暂停反应**\n当愤怒升起时，大脑前额叶皮层（理性思考区）会被抑制。给自己至少10分钟的冷静时间。\n\n**2. 识别触发点**\n问自己：是什么具体事件触发了我的愤怒？这个事件触及了我什么核心需求或价值观？\n\n**3. 身体觉察**\n愤怒在身体上会有表现：心跳加速、肌肉紧绷、呼吸变浅。注意这些信号，它们是早期的警报系统。\n\n**4. 选择回应方式**\n你有选择权，而不是被愤怒控制：\n- 坚定地表达边界（"我不接受这样被对待"）\n- 进行高强度运动释放能量\n- 写一封不寄出的信\n- 使用"我"陈述句表达感受\n\n**长期策略：**\n- 提升情绪词汇量，更精准地表达感受\n- 练习宽恕（宽恕不是认可，而是解放自己）\n- 必要时寻求专业帮助\n\n愤怒可以成为守护边界、推动正义的力量，关键在于如何驾驭它。',
        source: '情绪管理',
        date: '2024-10-28',
        readTime: 9,
        emotionTags: ['愤怒', '平静']
      }
    ]

    // ============ 计算属性 ============
    const filteredByCategory = (catKey) => {
      return articles.filter(a => a.category === catKey)
    }

    const filteredArticles = computed(() => {
      return articles.filter(article => {
        // 按分类筛选
        if (article.category !== activeCategory.value) return false

        // 按情绪标签筛选
        if (activeEmotionFilter.value && !article.emotionTags.includes(activeEmotionFilter.value)) return false

        // 按搜索关键词筛选
        if (searchQuery.value) {
          const q = searchQuery.value.toLowerCase()
          return (
            article.title.toLowerCase().includes(q) ||
            article.summary.toLowerCase().includes(q) ||
            article.content.toLowerCase().includes(q) ||
            article.emotionTags.some(tag => tag.toLowerCase().includes(q))
          )
        }

        return true
      })
    })

    // ============ 方法 ============
    const getCategoryGradient = (category) => {
      const gradients = {
        hot: 'linear-gradient(135deg, #f093fb, #f5576c)',
        healing: 'linear-gradient(135deg, #4facfe, #00f2fe)',
        psychology: 'linear-gradient(135deg, #43e97b, #38f9d7)'
      }
      return gradients[category] || gradients.hot
    }

    const openArticle = (article) => {
      selectedArticle.value = article
      document.body.style.overflow = 'hidden'
    }

    const closeArticle = () => {
      selectedArticle.value = null
      document.body.style.overflow = ''
    }

    return {
      categories,
      emotionFilters,
      activeCategory,
      activeEmotionFilter,
      searchQuery,
      loading,
      selectedArticle,
      filteredArticles,
      filteredByCategory,
      getCategoryGradient,
      openArticle,
      closeArticle
    }
  }
}
</script>

<style scoped>
.news-panel {
  font-family: 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #fff;
  user-select: none;
}

/* ============ 搜索栏 ============ */
.search-section {
  margin-bottom: 16px;
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  transition: all 0.3s ease;
}

.search-bar:focus-within {
  border-color: rgba(255, 255, 255, 0.25);
  background: rgba(255, 255, 255, 0.08);
  box-shadow: 0 0 20px rgba(255, 255, 255, 0.03);
}

.search-icon {
  opacity: 0.4;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  color: #fff;
  font-size: 14px;
  font-family: inherit;
}

.search-input::placeholder {
  color: rgba(255, 255, 255, 0.3);
}

.search-clear {
  border: none;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  transition: background 0.2s ease;
}

.search-clear:hover {
  background: rgba(255, 255, 255, 0.2);
}

/* ============ 过滤芯片 ============ */
.filter-chips {
  display: flex;
  gap: 6px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.chip {
  padding: 6px 14px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.04);
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  transition: all 0.25s ease;
  font-size: 12px;
  font-family: inherit;
}

.chip:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.chip.active {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  color: #fff;
}

/* ============ 分类标签页 ============ */
.category-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.cat-tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.03);
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 14px;
  font-family: inherit;
  flex: 1;
  justify-content: center;
}

.cat-tab:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.cat-tab.active {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #fff;
  box-shadow: 0 0 15px rgba(255, 255, 255, 0.03);
}

.cat-icon {
  font-size: 16px;
}

.cat-count {
  font-size: 11px;
  opacity: 0.4;
  margin-left: 2px;
}

/* ============ 加载骨架 ============ */
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.skeleton-card {
  padding: 20px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skeleton-line {
  height: 14px;
  background: linear-gradient(90deg, rgba(255,255,255,0.04) 0%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0.04) 100%);
  background-size: 200% 100%;
  animation: shimmer 1.5s ease infinite;
  border-radius: 8px;
}

.skeleton-line.w-20 { width: 20%; }
.skeleton-line.w-40 { width: 40%; }
.skeleton-line.w-50 { width: 50%; }
.skeleton-line.w-60 { width: 60%; }
.skeleton-line.w-80 { width: 80%; }

.skeleton-line-group {
  display: flex;
  gap: 12px;
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

/* ============ 文章网格 ============ */
.articles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.article-card {
  position: relative;
  border-radius: 18px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.35s ease;
  border: 1px solid rgba(255, 255, 255, 0.06);
  background: rgba(255, 255, 255, 0.03);
  min-height: 220px;
  display: flex;
  flex-direction: column;
}

.article-card:hover {
  transform: translateY(-4px);
  border-color: rgba(255, 255, 255, 0.15);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
}

.card-gradient-bg {
  height: 80px;
  opacity: 0.6;
  transition: opacity 0.3s ease;
}

.article-card:hover .card-gradient-bg {
  opacity: 1;
}

.card-content {
  padding: 16px 18px 18px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.card-category {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1px;
  opacity: 0.5;
  font-weight: 600;
}

.card-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  transition: color 0.3s ease;
}

.article-card:hover .card-title {
  color: #4facfe;
}

.card-summary {
  margin: 0;
  font-size: 13px;
  opacity: 0.6;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.card-tags {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.card-tag {
  font-size: 11px;
  padding: 2px 8px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 10px;
  opacity: 0.5;
}

.card-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  opacity: 0.4;
  margin-top: 4px;
}

.card-source {
  font-weight: 500;
}

.card-readtime {
  margin-left: auto;
}

/* ============ 空状态 ============ */
.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  opacity: 0.4;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

/* ============ 文章对话框 ============ */
.article-dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
  animation: fadeIn 0.25s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.article-dialog {
  background: rgba(20, 20, 35, 0.97);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  max-width: 600px;
  width: 100%;
  max-height: 85vh;
  overflow-y: auto;
  position: relative;
  animation: slideUp 0.35s ease;
}

@keyframes slideUp {
  from { transform: translateY(30px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.article-dialog::-webkit-scrollbar {
  width: 4px;
}

.article-dialog::-webkit-scrollbar-track {
  background: transparent;
}

.article-dialog::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.15);
  border-radius: 4px;
}

.dialog-close {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.3);
  color: #fff;
  font-size: 16px;
  cursor: pointer;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s ease;
}

.dialog-close:hover {
  background: rgba(0, 0, 0, 0.5);
}

.dialog-header {
  padding: 32px 28px 24px;
  position: relative;
}

.dialog-category {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 1px;
  opacity: 0.6;
  font-weight: 600;
}

.dialog-title {
  margin: 8px 0 12px;
  font-size: 24px;
  font-weight: 700;
  line-height: 1.3;
}

.dialog-meta {
  font-size: 13px;
  opacity: 0.5;
  display: flex;
  gap: 6px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.meta-dot {
  opacity: 0.3;
}

.dialog-tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.dialog-tag {
  font-size: 12px;
  padding: 4px 12px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  opacity: 0.7;
}

.dialog-body {
  padding: 24px 28px 32px;
}

.dialog-content-text {
  margin: 0;
  font-size: 15px;
  line-height: 1.8;
  opacity: 0.85;
  white-space: pre-line;
}

/* ============ 响应式 ============ */
@media (max-width: 480px) {
  .cat-tab {
    padding: 8px 12px;
    font-size: 12px;
  }

  .articles-grid {
    grid-template-columns: 1fr;
  }

  .article-card {
    min-height: 180px;
  }

  .dialog-header {
    padding: 24px 20px 20px;
  }

  .dialog-body {
    padding: 20px;
  }

  .dialog-title {
    font-size: 20px;
  }
}
</style>
