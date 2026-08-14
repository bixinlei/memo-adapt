# MEmoAdapt - 多模态情绪感知与自适应交互平台

## 快速启动

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 启动后端 (终端1)

```bash
cd backend
python main.py
```

API 服务运行在 http://localhost:8000

### 4. 启动前端 (终端2)

```bash
cd frontend
npm run dev
```

前端页面运行在 http://localhost:5173

### 5. 打开浏览器

访问 http://localhost:5173 → 注册账号 → 进入仪表盘

---

## 项目结构

```
memo-adapt/
├── backend/                     # FastAPI 后端
│   ├── main.py                  # 入口
│   ├── requirements.txt         # 依赖
│   └── app/
│       ├── api/
│       │   ├── auth.py          # 用户认证 API
│       │   ├── emotion.py       # 情感分析 API + WebSocket
│       │   └── config.py        # 配置管理 API
│       ├── services/
│       │   ├── emotion_service.py  # 核心情感分析引擎
│       │   └── auth_service.py     # 认证服务
│       ├── models.py            # 数据库模型
│       ├── schemas.py           # 数据模型
│       ├── database.py          # 数据库连接
│       └── config.py            # 后端配置
├── frontend/                    # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Dashboard.vue    # 主仪表盘
│   │   │   ├── Login.vue        # 登录/注册
│   │   │   ├── History.vue      # 历史记录
│   │   │   └── Settings.vue     # 设置面板
│   │   ├── components/
│   │   │   ├── EmotionRadar.vue     # 情绪雷达图
│   │   │   ├── EmotionTimeline.vue  # 情绪时间线
│   │   │   ├── BreathingGuide.vue   # 呼吸引导
│   │   │   ├── EmotionBadge.vue     # 情绪徽章
│   │   │   ├── Sidebar.vue          # 侧边栏
│   │   │   └── Navbar.vue           # 顶栏
│   │   ├── stores/              # Pinia 状态管理
│   │   ├── styles/
│   │   │   ├── emotion-theme.scss   # 情绪化UI主题
│   │   │   └── global.scss          # 全局样式
│   │   └── api/index.js         # API 调用层
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## API 接口一览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |
| GET | /api/auth/profile | 获取用户信息 |
| POST | /api/emotion/analyze | 文本情感分析 |
| POST | /api/emotion/analyze-multi | 多模态情感分析 |
| WS | /api/emotion/ws | WebSocket 实时推送 |
| GET | /api/emotion/history | 情感历史记录 |
| GET | /api/emotion/history/stats | 情感统计 |
| GET | /api/emotion/history/trend | 情感趋势 |
| GET | /api/emotion/history/export | 导出 CSV/JSON |
| GET | /api/config | 获取配置 |
| PUT | /api/config | 更新配置 |

## 技术栈

- **后端**: Python 3.14, FastAPI, SQLAlchemy, SQLite, JWT
- **前端**: Vue 3, Vite, Element Plus, ECharts, Pinia
- **特色**: 自定义情绪化UI主题 (9种情绪色系), WebSocket 实时推送
