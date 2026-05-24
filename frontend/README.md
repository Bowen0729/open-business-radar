# Open Business Radar Frontend

基于 Vue 3 + TypeScript + Vite + Pinia + Element Plus 的开源商机发现平台前端。

## 技术栈

- Vue 3.5.13
- TypeScript 5.6.2
- Vite 6.0.5
- Pinia 2.2.5
- Vue Router 4.4.5
- Axios 1.7.9
- Element Plus 2.8.4

## 项目结构

```
src/
├── components/          # 公共组件
│   ├── Header.vue
│   ├── DailyInsightCard.vue
│   ├── OpportunityCard.vue
│   └── TrendingTable.vue
├── pages/              # 页面组件
│   ├── Home.vue
│   ├── Trending.vue
│   ├── Analysis.vue
│   └── Detail.vue
├── router/             # 路由配置
│   └── index.ts
├── store/              # 状态管理
│   └── opportunity.ts
├── services/           # API 服务
│   └── api.ts
├── assets/            # 静态资源
└── main.ts           # 入口文件
```

## 快速开始

### 环境配置

创建 `.env.development` 文件：

```bash
VITE_API_BASE_URL=http://localhost:8000
```

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 构建生产版本

```bash
npm run build
```

### 预览生产构建

```bash
npm run preview
```

## API 集成

### 后端接口

项目已集成真实后端 API，接口地址：`http://localhost:8000`

#### 可用接口

- `GET /opportunities` - 获取商机列表
- `GET /trending` - 获取趋势数据
- `GET /daily-insight` - 获取每日总结
- `GET /opportunity/:repo` - 获取项目详情

### CORS 配置

如果遇到 CORS 错误，请确保后端已开启 CORS 支持：

```python
# FastAPI 示例
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 页面说明

### 首页 (/)
- 展示 AI 生成的每日洞察
- Top 10 商业机会卡片列表
- GitHub Trending 数据表格
- 自动加载所有数据

### 趋势页 (/trending)
- 完整的 GitHub Trending 数据表格
- 支持按语言和 Stars 排序
- 自动加载趋势数据

### 数据分析页 (/analysis)
- 商机数据卡片展示
- 趋势评分和机会评分可视化
- 自动加载商机数据

### 详情页 (/opportunity/:repo)
- 项目详细信息
- 目标用户、可提供服务、变现方式
- 自动加载项目详情

## 状态管理

使用 Pinia 进行全局状态管理：

```typescript
// 获取数据
await store.fetchOpportunities()
await store.fetchTrending()
await store.fetchDailyInsight()
await store.fetchOpportunityDetail(repo)

// 访问状态
const opportunities = computed(() => store.opportunities)
const trending = computed(() => store.trending)
const dailyInsight = computed(() => store.dailyInsight)
const loading = computed(() => store.loading)
const error = computed(() => store.error)
```

## 错误处理

所有页面都包含：
- Loading 状态（骨架屏）
- Error 提示（Alert 组件）
- 统一的错误处理

## 开发说明

### 添加新页面

1. 在 `src/pages/` 创建页面组件
2. 在 `src/router/index.ts` 添加路由配置
3. 在 Header 组件中添加导航链接（如需要）

### 添加新组件

1. 在 `src/components/` 创建组件
2. 在需要的页面中导入并使用

### 修改 API

编辑 `src/services/api.ts` 中的 `ApiService` 类方法。

## 浏览器支持

- Chrome (最新版本)
- Firefox (最新版本)
- Safari (最新版本)
- Edge (最新版本)

## 许可证

MIT
