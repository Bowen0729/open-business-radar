# Open Business Radar

从 GitHub Trending 中发现技术趋势，并通过 AI 分析识别潜在商业机会的开源系统。

## 项目简介

Open Business Radar 是一个自动化系统，用于：

1. **数据采集** - 抓取 GitHub Trending 页面和 API 数据
2. **趋势分析** - 分析仓库增长趋势和技术热度
3. **AI 分析** - 使用 LLM 识别潜在商业机会
4. **报告生成** - 输出结构化的商机报告

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        API Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   /health    │  │  /trending   │  │/opportunities│       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      Service Layer                           │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │OpportunityService│  │  ReportService   │                 │
│  └──────────────────┘  └──────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                     Analyzer Layer                           │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │  TrendAnalyzer   │  │OpportunityAnalyzer│                │
│  └──────────────────┘  └──────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    Collector Layer                           │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │TrendingCollector │  │   API Collector  │                 │
│  └──────────────────┘  └──────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

## 项目结构

```
open-business-radar/
├── app/
│   ├── collectors/          # 数据采集模块
│   │   ├── github_trending_collector.py
│   │   └── github_api_collector.py
│   ├── analyzers/           # 数据分析模块
│   │   ├── trend_analyzer.py
│   │   └── opportunity_analyzer.py
│   ├── services/            # 业务服务模块
│   │   ├── opportunity_service.py
│   │   └── intelligence_service.py
│   ├── storage/             # 数据存储模块
│   │   ├── database.py
│   │   ├── repo_repository.py
│   │   └── opportunity_repository.py
│   ├── models/              # 数据模型
│   │   ├── repo.py
│   │   ├── opportunity.py
│   │   └── schemas.py
│   ├── llm/                 # AI 调用封装
│   │   ├── llm_client.py
│   │   └── prompt_manager.py
│   ├── api/                 # FastAPI 接口
│   │   └── main.py
│   ├── scheduler/           # 定时任务
│   │   └── scheduler.py
│   ├── utils/               # 通用工具
│   │   ├── logger.py
│   │   └── time_utils.py
│   └── configs/             # 配置管理
│       └── settings.py
├── scripts/                 # 脚本文件
├── tests/                   # 测试文件
├── requirements.txt         # 依赖列表
└── README.md               # 项目说明
```

## 运行方式

### 1. 安装依赖

```bash
pip install -r requirements.txt
playwright install
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
DEBUG=true
DATABASE_URL=sqlite:///./open_business_radar.db
GITHUB_API_TOKEN=your_github_token
LLM_API_KEY=your_llm_api_key
```

### 3. 启动 API 服务

```bash
cd open-business-radar
uvicorn app.api.main:app --reload
```

访问 http://localhost:8000/docs 查看 API 文档。

### 4. 运行定时任务

```bash
python -c "from app.scheduler.scheduler import init_scheduler; s = init_scheduler(); s.start()"
```

## API 接口

### 健康检查
```bash
GET /health
```

### 获取 Trending
```bash
GET /trending?language=python&since=daily&limit=10
```

### 获取商业机会
```bash
GET /opportunities?language=python&min_confidence=0.5&limit=10
```

### 获取机会详情
```bash
GET /opportunities/{opportunity_id}
```

## 未来计划

- [ ] 实现 GitHub Trending 页面抓取
- [ ] 实现 GitHub API 数据获取
- [ ] 实现趋势评分算法
- [ ] 集成 LLM 进行商机分析
- [ ] 添加数据持久化和缓存
- [ ] 实现报告导出功能（PDF、Markdown）
- [ ] 添加 Web UI 界面
- [ ] 支持多语言分析
- [ ] 添加邮件/通知功能

## 技术栈

- **Python 3.11**
- **FastAPI** - Web 框架
- **Pydantic** - 数据验证
- **SQLAlchemy** - ORM
- **Playwright** - 页面抓取
- **APScheduler** - 定时任务

## License

MIT License
