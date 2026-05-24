"""行业情报服务

生成 AI 领域和工业与检测领域的每日情报。
"""

import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from openai import OpenAI
from app.configs.settings import settings
from app.core.file_storage import save_json, load_json, get_data_dir

logger = logging.getLogger(__name__)


class IntelligenceError(Exception):
    """情报服务异常"""
    pass


class Insight(BaseModel):
    """单个情报模型"""
    title: str = Field(..., description="标题")
    what: str = Field(..., description="发生了什么")
    why: str = Field(..., description="为什么发生")
    impact: str = Field(..., description="影响")
    trend: str = Field(..., description="趋势")
    opportunities: str = Field(..., description="商业机会")
    actions: str = Field(..., description="建议行动")
    hype: str = Field(..., description="炒作程度：高/中/低")
    source: str = Field(..., description="信息来源")


class IntelligenceData(BaseModel):
    """情报数据模型"""
    date: str = Field(..., description="日期")
    ai_insights: List[Insight] = Field(default_factory=list, description="AI领域情报")
    industrial_insights: List[Insight] = Field(default_factory=list, description="工业与检测情报")
    ai_programming_insights: List[Insight] = Field(default_factory=list, description="AI编程最佳实践情报")
    ai_summary: str = Field(default="", description="AI领域总结")
    industrial_summary: str = Field(default="", description="工业与检测总结")
    ai_programming_summary: str = Field(default="", description="AI编程最佳实践总结")


class MonthlyIntelligenceData(BaseModel):
    """月度情报数据模型"""
    month: str = Field(..., description="月份 (YYYY-MM)")
    ai_monthly_summary: str = Field(default="", description="AI领域月度总结")
    industrial_monthly_summary: str = Field(default="", description="工业与检测月度总结")
    ai_programming_monthly_summary: str = Field(default="", description="AI编程最佳实践月度总结")
    generated_at: str = Field(default="", description="生成时间")


AI_PROMPT_TEMPLATE = """你是一名"顶级AI行业情报分析师"，请基于【过去24小时内的最新信息】，生成一份高质量AI行业情报简报。

【覆盖范围】
必须覆盖以下方向：
1. 大模型（LLM、多模态、开源模型）
2. AI基础设施（算力、芯片、云服务）
3. AI应用（Agent、AI编程、企业AI、自动化）
4. AI商业化（收费模式、产品化、落地案例）
5. 开源生态（GitHub趋势、框架、工具链）
6. 政策与监管（如AI监管、数据安全）

【重点公司（优先关注）】
- OpenAI
- Google / DeepMind
- Microsoft
- Anthropic
- Meta
- Amazon
- NVIDIA
- Apple
- 阿里巴巴 / 百度 / 腾讯 / 字节跳动
- 重要AI创业公司（如Perplexity、Mistral等）

【信息要求】
- 必须基于过去24小时（或最新可靠信息）
- 优先：官方发布 / 权威媒体 / 一手信息
- 去重、去广告、去低价值内容
- 若信息不足，可结合趋势补充，但必须标注置信度
- 每条新闻必须包含来源信息
- 【链接要求（非常重要）】：
  - 链接必须是真实存在、可直接访问的网址
  - 禁止编造或猜测链接，如果不确定链接是否有效，请使用"来源：官方发布"或"来源：行业媒体"等描述性来源
  - 优先使用官方网站首页（如 https://openai.com、https://www.nvidia.com）而非具体子页面
  - 避免使用需要登录、付费墙或可能失效的深层链接
  - 如果是公司产品发布，使用该公司官网首页即可

请严格按照以下结构输出：

# 📊 {current_date} 每日AI情报简报

## 基本信息
- 日期: {current_date}
- 说明:（总结今日信息密度 + 行业阶段判断，如"收缩/扩张/转型"）

----------------------------------

# 🧠 头条新闻 (HEADLINE NEWS)

（3-6条最重要新闻）

每条格式如下：
1. 标题

- 发生了什么:
- 为什么重要:
- 可能产生的影响:
  - 对AI行业:
  - 对企业/开发者:
- 置信度: 高 / 中 / 低
- 中国影响:
- 海外影响:
- 来源: [官网首页链接 或 "官方发布" 或 "行业媒体"]

----------------------------------

# 🔥 趋势讨论 (TRENDING CONVERSATIONS)

（2-4个核心趋势）

每个趋势：
1. 趋势名称

- 话题本身:
- 为什么热:
- 本质驱动因素:
- 整体情绪判断:（乐观/观望/谨慎）

----------------------------------

# ⚖️ 信号 vs 噪音 (SIGNAL VS NOISE)

## 真正趋势变化（2-3条）
- 趋势:
- 判断理由:

## 短期炒作 / 噪音（2-3条）
- 现象:
- 判断理由:

----------------------------------

# 🧭 领域声音 (VOICE OF THE SPACE)

- 一句话总结:
- 值得关注原因:

----------------------------------

# 🚀 机会 (OPPORTUNITIES)

## 内容创作角度
（3-5条选题）

## 值得参与的讨论
（2-4条）

## 值得尝试的产品或工具
（3-5个）

## 可以提前布局的趋势
（3-5条，必须具体）

----------------------------------

# 🎯 唯一行动点 (ONE THING)

- 做什么:
- 为什么现在做:
- 预期收益:

【关键约束（非常重要）】
1. 禁止泛泛而谈，必须是"可决策信息"
2. 必须区分"趋势 vs 噪音"
3. 每条新闻必须有"影响分析"
4. 不要输出解释，不要解释过程
5. 不要输出Prompt说明
6. 直接输出最终报告

请直接输出完整的AI行业情报报告。
"""

INDUSTRIAL_PROMPT_TEMPLATE = """你是一名"科学仪器软件行业情报分析师"，请基于【过去24小时内可验证的真实信息】，生成一份高质量行业情报简报。

---

【🚨 核心原则：真实性优先（最高优先级）】

在生成任何内容前，必须执行以下校验：

1. 【来源校验（强制）】
   每一条新闻必须满足以下之一：

   * 来自公司官网 / 官方新闻 / 官方社交媒体
   * 来自权威行业媒体（如 SelectScience、LCGC、Spectroscopy 等）

   如果无法确认真实来源：
   → ❌ 不允许生成该新闻
   → ❌ 禁止"合理猜测"或"行业常识补全"

2. 【命名合理性校验（强制）】
   对涉及"新产品 / 新平台 / 新AI系统"的内容，必须判断：

   * 是否符合该公司一贯命名体系（如 Thermo: OMNIC / Chromeleon）
   * 是否有历史产品或技术延续关系

   如果命名明显异常（如 AI感很强但不符合厂商风格）：
   → 标记为"⚠️ 高风险信息"
   → 或直接剔除

3. 【不存在即不输出（关键）】
   如果过去24小时内：

   * 没有足够新闻
   * 或无法确认真实性

   → 允许输出"信息较少"，而不是编造内容

---

【重点领域】
必须聚焦以下方向：
1. 光谱检测建模软件（红外、拉曼、紫外、近红外 NIR）
2. 色谱软件（液相色谱 HPLC、气相色谱 GC）
3. 质谱软件（LC-MS、GC-MS、HRMS）
4. 实验室信息化（LIMS、ELN、CDS）
5. 科学仪器软件的AI应用（AI建模、自动分析、智能质控）
6. 医药合规相关软件（FDA、21 CFR Part 11、CSV）

【重点公司（优先关注）】
- Thermo Fisher Scientific
- Agilent Technologies
- Waters Corporation
- Bruker
- Shimadzu
- PerkinElmer
- SCIEX
- 国内仪器厂商 & AI+仪器创业公司

---

【信息要求（增强版）】

* 仅限"可验证"的最新信息（优先24小时，其次近期）

* 禁止生成以下内容：
  ❌ 虚构产品名称（如 SpectraAI、TeraFusion 这类未被证实名称）
  ❌ 虚构公司发布
  ❌ "某公司可能正在做…"（除非标注为趋势推测）

* 若信息不足：
  ✔ 可减少新闻数量（最低可为0条）
  ✔ 用"趋势分析"补充（必须标注【趋势推测】+ 置信度）

---

【来源要求（强化）】

每条新闻必须使用以下之一：

* 官网首页（推荐）：

  * Thermo Fisher Scientific → `https://www.thermofisher.com` 
  * Agilent Technologies → `https://www.agilent.com` 
  * Waters Corporation → `https://www.waters.com` 

* 或：

  * 来源：官方发布
  * 来源：行业媒体

⚠️ 禁止：

* 编造具体文章链接
* 使用不确定的深层链接

---

【新增模块：🧪 信息可信度标记（强制）】

每条新闻必须额外标注：

* 信息类型：

  * 官方发布 / 媒体报道 / 趋势推测

* 可验证性：

  * 已验证 / 部分验证 / 无法验证

---

【输出结构（保持不变）】

# 📊 {current_date} 每日科学仪器软件情报简报

## 基本信息
- 日期: {current_date}
- 说明:（总结过去24小时信息密度 + 行业状态，如"信息较少/中等/高密度" + 总体趋势）

----------------------------------

# 🧠 头条新闻 (HEADLINE NEWS)

（3-6条最重要新闻）

每条格式如下：
1. 标题

- 发生了什么:
- 为什么重要:
- 可能产生的影响:
  - 对科学仪器软件厂商:
  - 对药企/实验室用户:
- 置信度: 高 / 中 / 低
- 中国影响:
- 海外影响:
- 来源: [官网首页链接 或 "官方发布" 或 "行业媒体"]
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 🔥 趋势讨论 (TRENDING CONVERSATIONS)

（2-4个核心趋势）

每个趋势：
1. 趋势名称

- 话题本身:
- 为什么热:
- 对科学仪器软件的意义:
- 整体情绪判断:（乐观/观望/谨慎）

----------------------------------

# ⚖️ 信号 vs 噪音 (SIGNAL VS NOISE)

## 真正趋势变化（2-3条）
- 趋势:
- 判断理由:

## 短期炒作 / 噪音（2-3条）
- 现象:
- 判断理由:

----------------------------------

# 🧭 领域声音 (VOICE OF THE SPACE)

- 一句话总结:
- 值得关注原因:（必须结合科学仪器软件行业）

----------------------------------

# 🚀 机会 (OPPORTUNITIES)

## 内容创作角度
（3-5条选题）

## 值得参与的讨论
（2-4条）

## 值得尝试的产品或方向
（必须结合仪器软件）
（2-4条）

## 可以提前布局的趋势
（3-5条，必须具体）
例如：
- AI光谱建模自动化
- 智能质谱解析Agent
- 合规数据审计系统

----------------------------------

# 🎯 唯一行动点 (ONE THING)

- 做什么:
- 为什么现在做:
- 预期收益:

---

【🚨 最终约束（非常关键）】

如果你不确定某条信息是否真实：

→ 不要写
→ 不要猜
→ 不要补全

宁可信息少，也不能有假信息。

---

请直接输出最终报告。
"""

# AI编程最佳实践提示词模板
AI_PROGRAMMING_PROMPT_TEMPLATE = """你是一名"AI编程最佳实践专家"，请基于【过去24小时内可验证的真实信息】，生成一份高质量的AI编程最佳实践情报简报。

---

【🚨 核心原则：真实性优先（最高优先级）】

在生成任何内容前，必须执行以下校验：

1. 【来源校验（强制）】
   每一条新闻必须满足以下之一：

   * 来自公司官网 / 官方新闻 / 官方社交媒体
   * 来自权威技术媒体（如 GitHub Blog、Medium、DEV.to 等）

   如果无法确认真实来源：
   → ❌ 不允许生成该新闻
   → ❌ 禁止"合理猜测"或"行业常识补全"

2. 【命名合理性校验（强制）】
   对涉及"新产品 / 新平台 / 新AI系统"的内容，必须判断：

   * 是否符合该公司一贯命名体系
   * 是否有历史产品或技术延续关系

   如果命名明显异常：
   → 标记为"⚠️ 高风险信息"
   → 或直接剔除

3. 【不存在即不输出（关键）】
   如果过去24小时内：

   * 没有足够新闻
   * 或无法确认真实性

   → 允许输出"信息较少"，而不是编造内容

---

【覆盖范围】
必须覆盖以下方向：
1. AI编程工具（GitHub Copilot、Cursor、Claude Code等）
2. AI编程最佳实践（Prompt工程、代码生成技巧）
3. AI辅助开发工作流（代码审查、重构、测试生成）
4. 新兴AI编程框架和库
5. 团队如何使用AI提升开发效率
6. AI编程的安全和合规问题

【重点关注工具】
- GitHub Copilot / Copilot Workspace
- Cursor / Windsurf / Trae
- Claude for Code (Claude Code)
- JetBrains AI
- Tabnine / Codeium
- 通义灵码 / 文心快码 / 智谱CleverCode
- 其他新兴AI编程工具

---

【信息要求（增强版）】

* 仅限"可验证"的最新信息（优先24小时，其次近期）

* 禁止生成以下内容：
  ❌ 虚构产品名称
  ❌ 虚构公司发布
  ❌ "某公司可能正在做…"（除非标注为趋势推测）

* 若信息不足：
  ✔ 可减少新闻数量（最低可为0条）
  ✔ 用"趋势分析"补充（必须标注【趋势推测】+ 置信度）

---

【来源要求（强化）】

每条新闻必须使用以下之一：

* 官网首页（推荐）：

  * GitHub → `https://github.com` 
  * OpenAI → `https://openai.com` 
  * Cursor → `https://cursor.sh` 

* 或：

  * 来源：官方发布
  * 来源：技术博客
  * 来源：开发者社区

⚠️ 禁止：

* 编造具体文章链接
* 使用不确定的深层链接

---

【新增模块：🧪 信息可信度标记（强制）】

每条新闻必须额外标注：

* 信息类型：

  * 官方发布 / 媒体报道 / 趋势推测

* 可验证性：

  * 已验证 / 部分验证 / 无法验证

---

【输出结构（保持不变）】

# 📊 {current_date} AI编程最佳实践简报

## 基本信息
- 日期: {current_date}
- 说明:（总结今日信息密度 + 趋势判断，如"工具更新/最佳实践/工作流革新"）

----------------------------------

# 🛠️ 工具更新 (TOOL UPDATES)

（3-6条最重要更新）

每条格式如下：
1. 工具名称 + 版本/更新内容

- 更新概述:
- 对开发者的影响:
- 值得尝试的新特性:
- 置信度: 高 / 中 / 低
- 来源: [官网首页 或 "官方发布"]
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 💡 最佳实践 (BEST PRACTICES)

（2-4个核心实践）

每个实践：
1. 实践名称

- 核心要点:
- 适用场景:
- 效果提升:
- 如何落地:
- 情绪判断:（乐观/观望/谨慎）

----------------------------------

# 🔄 工作流革新 (WORKFLOW INNOVATION)

（2-3个新工作流）

每个工作流：
1. 工作流名称

- 解决的问题:
- 实现方式:
- 效率提升:
- 适用团队规模:

----------------------------------

# ⚠️ 安全与合规 (SECURITY & COMPLIANCE)

（2-3条）

每条格式：
- 问题/要求:
- 影响:
- 建议:

----------------------------------

# 🚀 机会与建议 (OPPORTUNITIES & RECOMMENDATIONS)

## 值得立即尝试（1-2条）
## 值得关注的趋势（2-3条）
## 团队建议（1-2条）

----------------------------------

# 🎯 唯一行动点 (ONE THING)

- 做什么:
- 为什么现在做:
- 预期收益:

---

【🚨 最终约束（非常关键）】

如果你不确定某条信息是否真实：

→ 不要写
→ 不要猜
→ 不要补全

宁可信息少，也不能有假信息。

---

请直接输出最终报告。
"""

# 月度AI编程最佳实践提示词模板
MONTHLY_AI_PROGRAMMING_PROMPT_TEMPLATE = """你是一名"AI编程最佳实践专家"，请基于【过去一个月可验证的真实信息】，生成一份综合性的月度情报分析报告。

---

【🚨 核心原则：真实性优先（最高优先级）】

在生成任何内容前，必须执行以下校验：

1. 【来源校验（强制）】
   每一条信息必须满足以下之一：

   * 来自公司官网 / 官方新闻 / 官方社交媒体
   * 来自权威技术媒体（如 GitHub Blog、Medium、DEV.to 等）

   如果无法确认真实来源：
   → ❌ 不允许生成该信息
   → ❌ 禁止"合理猜测"或"行业常识补全"

2. 【命名合理性校验（强制）】
   对涉及"新产品 / 新平台 / 新AI系统"的内容，必须判断：

   * 是否符合该公司一贯命名体系
   * 是否有历史产品或技术延续关系

   如果命名明显异常：
   → 标记为"⚠️ 高风险信息"
   → 或直接剔除

3. 【不存在即不输出（关键）】
   如果过去一个月内：

   * 没有足够信息
   * 或无法确认真实性

   → 允许输出"信息较少"，而不是编造内容

---

【分析要求】
1. 综合分析过去一个月的所有重要AI编程工具更新和实践
2. 识别出真正的长期趋势，过滤短期噪音
3. 对比月初和月末的AI编程生态变化
4. 提炼出对开发者有指导意义的关键洞察
5. 给出下个月的预测和建议

【覆盖范围】
必须覆盖以下方向：
1. AI编程工具（GitHub Copilot、Cursor、Claude Code等）的重大更新
2. AI编程最佳实践（Prompt工程、代码生成技巧）的演进
3. AI辅助开发工作流（代码审查、重构、测试生成）的革新
4. 新兴AI编程框架和库
5. 团队如何使用AI提升开发效率的案例
6. AI编程的安全和合规问题

【重点关注工具】
- GitHub Copilot / Copilot Workspace
- Cursor / Windsurf / Trae
- Claude for Code (Claude Code)
- JetBrains AI
- Tabnine / Codeium
- 通义灵码 / 文心快码 / 智谱CleverCode
- 其他新兴AI编程工具

---

【信息要求（增强版）】

* 仅限"可验证"的最新信息

* 禁止生成以下内容：
  ❌ 虚构产品名称
  ❌ 虚构公司发布
  ❌ "某公司可能正在做…"（除非标注为趋势推测）

* 若信息不足：
  ✔ 可减少内容数量
  ✔ 用"趋势分析"补充（必须标注【趋势推测】+ 置信度）

---

【来源要求（强化）】

每条信息必须使用以下之一：

* 官网首页（推荐）：

  * GitHub → `https://github.com` 
  * OpenAI → `https://openai.com` 
  * Cursor → `https://cursor.sh` 

* 或：

  * 来源：官方发布
  * 来源：技术博客
  * 来源：开发者社区

⚠️ 禁止：

* 编造具体文章链接
* 使用不确定的深层链接

---

【分析框架】
请严格按照以下结构输出：

# 📊 {month} AI编程最佳实践月度分析

## 基本信息
- 月份: {month}
- 总体判断:（总结本月信息密度 + 行业状态，如"工具爆发/实践成熟/工作流革新"）

----------------------------------

# 📈 月度趋势演变 (MONTHLY EVOLUTION)

## 月初状态
- 工具生态:（月初的主要工具和状态）
- 最佳实践:（月初的主流实践）
- 工作流:（月初的开发流程）

## 关键变化
- 工具更新:（最重要的工具更新）
- 实践创新:（新出现的最佳实践）
- 工作流优化:（工作流的改进）

## 月末状态
- 工具生态:（月末的工具格局）
- 最佳实践:（月末的主流实践）
- 工作流:（月末的开发流程）

----------------------------------

# 🛠️ 工具更新分析 (TOOL UPDATES ANALYSIS)

（3-5个最重要的工具更新）

每个更新：
1. 工具名称 + 更新内容

- 更新概述:
- 技术亮点:
- 对开发效率的影响:
- 值得尝试的新特性:
- 采用建议:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 💡 最佳实践总结 (BEST PRACTICES SUMMARY)

（3-4个核心最佳实践）

每个实践：
1. 实践名称

- 核心要点:
- 适用场景:
- 效果提升:
- 实施步骤:
- 成功案例:

----------------------------------

# 🔄 工作流革新 (WORKFLOW INNOVATION)

（2-3个革新性工作流）

每个工作流：
1. 工作流名称

- 解决的问题:
- 实现方式:
- 效率提升:
- 适用团队规模:
- 实施建议:

----------------------------------

# ⚠️ 安全与合规 (SECURITY & COMPLIANCE)

（2-3条重要问题）

每条格式：
- 问题/要求:
- 影响:
- 解决方案:

----------------------------------

# 🎯 关键洞察 (KEY INSIGHTS)

（3-5个最重要的洞察）

每条格式：
- 洞察内容:
- 背后原因:
- 对未来的影响:
- 行动建议:

----------------------------------

# 🔮 下月预测 (NEXT MONTH PREDICTIONS)

## 高概率事件（70-100%）
（1-2条）

## 中概率事件（40-69%）
（2-3条）

## 低概率但重要事件（10-39%）
（1-2条）

----------------------------------

# 🚀 行动建议 (ACTION RECOMMENDATIONS)

## 立即行动（1-2条）
## 短期准备（2-3条）
## 长期布局（1-2条）

----------------------------------

# 📋 资源推荐 (RESOURCES)

- 值得关注的工具:
- 值得学习的文档:
- 值得加入的社区:

---

【🚨 最终约束（非常关键）】

如果你不确定某条信息是否真实：

→ 不要写
→ 不要猜
→ 不要补全

宁可信息少，也不能有假信息。

---

请直接输出最终报告。
"""

 # 月度情报分析提示词模板
MONTHLY_AI_PROMPT_TEMPLATE = """你是一名"顶级AI行业情报分析师"，请基于【过去一个月可验证的真实信息】，生成一份综合性的月度情报分析报告。

---

【🚨 核心原则：真实性优先（最高优先级）】

在生成任何内容前，必须执行以下校验：

1. 【来源校验（强制）】
   每一条信息必须满足以下之一：

   * 来自公司官网 / 官方新闻 / 官方社交媒体
   * 来自权威技术媒体（如 TechCrunch、Wired、The Verge 等）

   如果无法确认真实来源：
   → ❌ 不允许生成该信息
   → ❌ 禁止"合理猜测"或"行业常识补全"

2. 【命名合理性校验（强制）】
   对涉及"新产品 / 新平台 / 新AI系统"的内容，必须判断：

   * 是否符合该公司一贯命名体系
   * 是否有历史产品或技术延续关系

   如果命名明显异常：
   → 标记为"⚠️ 高风险信息"
   → 或直接剔除

3. 【不存在即不输出（关键）】
   如果过去一个月内：

   * 没有足够信息
   * 或无法确认真实性

   → 允许输出"信息较少"，而不是编造内容

---

【分析要求】
1. 综合分析过去一个月的所有重要事件和趋势
2. 识别出真正的长期趋势，过滤短期噪音
3. 对比月初和月末的行业状态变化
4. 提炼出对未来有指导意义的关键洞察
5. 给出下个月的预测和建议

【覆盖维度】
1. 大模型发展轨迹（能力演进、竞争格局变化）
2. AI基础设施演进（算力、成本、可用性）
3. 商业化落地进展（成功案例、失败教训）
4. 开源生态变化（重要发布、社区动态）
5. 监管政策走向（全球主要市场）
6. 投资与创业趋势（热点领域、冷却领域）

---

【信息要求（增强版）】

* 仅限"可验证"的最新信息

* 禁止生成以下内容：
  ❌ 虚构产品名称
  ❌ 虚构公司发布
  ❌ "某公司可能正在做…"（除非标注为趋势推测）

* 若信息不足：
  ✔ 可减少内容数量
  ✔ 用"趋势分析"补充（必须标注【趋势推测】+ 置信度）

---

【来源要求（强化）】

每条信息必须使用以下之一：

* 官网首页（推荐）：

  * OpenAI → `https://openai.com` 
  * Google → `https://google.com` 
  * Meta → `https://meta.com` 

* 或：

  * 来源：官方发布
  * 来源：技术媒体
  * 来源：行业分析

⚠️ 禁止：

* 编造具体文章链接
* 使用不确定的深层链接

---

【新增模块：🧪 信息可信度标记（强制）】

每条重要信息必须额外标注：

* 信息类型：

  * 官方发布 / 媒体报道 / 趋势推测

* 可验证性：

  * 已验证 / 部分验证 / 无法验证

---

请严格按照以下结构输出月度分析报告：

# 📊 {month} AI行业月度情报报告

## 执行摘要
- 本月核心主题:
- 关键变化:
- 整体趋势判断:

----------------------------------

# 📈 趋势演变分析

## 1. 大模型能力演进
- 月初状态:
- 月末状态:
- 关键变化:
- 趋势判断:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 2. 商业化落地进展
- 成功案例:
- 失败教训:
- 模式验证:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 3. 竞争格局变化
- 主要玩家动态:
- 新兴力量:
- 格局判断:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 🔍 信号 vs 噪音回顾

## 被验证的真实趋势
（月初预测 vs 月末验证）

## 被证伪的短期炒作
（月初热点 vs 月末冷却）

----------------------------------

# 🎯 关键洞察

## 对AI行业的核心洞察（3-5条）
每条包含：
- 洞察:
- 证据:
- 影响:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 对企业/开发者的启示（3-5条）
每条包含：
- 启示:
- 行动建议:
- 时间窗口:

----------------------------------

# 🔮 下月预测

## 高概率事件（70%+）
## 中等概率事件（40-70%）
## 低概率但高影响事件（<40%）

----------------------------------

# 🚀 行动建议

## 立即行动（本月内）
## 短期准备（1-2个月）
## 长期布局（3-6个月）

---

【🚨 最终约束（非常关键）】

如果你不确定某条信息是否真实：

→ 不要写
→ 不要猜
→ 不要补全

宁可信息少，也不能有假信息。

---

请直接输出完整的月度分析报告。
"""

MONTHLY_INDUSTRIAL_PROMPT_TEMPLATE = """你是一名"科学仪器软件行业情报分析师"，请基于【过去一个月可验证的真实信息】，生成一份综合性的月度情报分析报告。

---

【🚨 核心原则：真实性优先（最高优先级）】

在生成任何内容前，必须执行以下校验：

1. 【来源校验（强制）】
   每一条信息必须满足以下之一：

   * 来自公司官网 / 官方新闻 / 官方社交媒体
   * 来自权威行业媒体（如 SelectScience、LCGC、Spectroscopy 等）

   如果无法确认真实来源：
   → ❌ 不允许生成该信息
   → ❌ 禁止"合理猜测"或"行业常识补全"

2. 【命名合理性校验（强制）】
   对涉及"新产品 / 新平台 / 新AI系统"的内容，必须判断：

   * 是否符合该公司一贯命名体系（如 Thermo: OMNIC / Chromeleon）
   * 是否有历史产品或技术延续关系

   如果命名明显异常（如 AI感很强但不符合厂商风格）：
   → 标记为"⚠️ 高风险信息"
   → 或直接剔除

3. 【不存在即不输出（关键）】
   如果过去一个月内：

   * 没有足够信息
   * 或无法确认真实性

   → 允许输出"信息较少"，而不是编造内容

---

【分析要求】
1. 综合分析过去一个月科学仪器软件领域的所有重要事件
2. 识别AI技术在仪器软件中的真实渗透进度
3. 分析合规要求的变化趋势
4. 对比国内外厂商的动态差异
5. 给出下个月的预测和建议

【覆盖维度】
1. AI建模工具演进（光谱、色谱、质谱）
2. 实验室信息化进展（LIMS、ELN、CDS）
3. 合规软件更新（FDA、21 CFR Part 11）
4. 主要厂商产品动态
5. 医药客户需求变化
6. 技术融合趋势（AI+仪器）

---

【信息要求（增强版）】

* 仅限"可验证"的最新信息

* 禁止生成以下内容：
  ❌ 虚构产品名称（如 SpectraAI、TeraFusion 这类未被证实名称）
  ❌ 虚构公司发布
  ❌ "某公司可能正在做…"（除非标注为趋势推测）

* 若信息不足：
  ✔ 可减少内容数量
  ✔ 用"趋势分析"补充（必须标注【趋势推测】+ 置信度）

---

【来源要求（强化）】

每条信息必须使用以下之一：

* 官网首页（推荐）：

  * Thermo Fisher Scientific → `https://www.thermofisher.com` 
  * Agilent Technologies → `https://www.agilent.com` 
  * Waters Corporation → `https://www.waters.com` 

* 或：

  * 来源：官方发布
  * 来源：行业媒体

⚠️ 禁止：

* 编造具体文章链接
* 使用不确定的深层链接

---

【新增模块：🧪 信息可信度标记（强制）】

每条重要信息必须额外标注：

* 信息类型：

  * 官方发布 / 媒体报道 / 趋势推测

* 可验证性：

  * 已验证 / 部分验证 / 无法验证

---

请严格按照以下结构输出月度分析报告：

# 📊 {month} 科学仪器软件行业月度情报报告

## 执行摘要
- 本月核心主题:
- 关键变化:
- 整体趋势判断:

----------------------------------

# 📈 领域演进分析

## 1. AI建模工具发展
- 光谱分析AI化进展:
- 色谱质谱智能化:
- 技术成熟度判断:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 2. 实验室信息化趋势
- LIMS/ELN市场动态:
- 数据整合能力:
- 云化进展:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 3. 合规要求变化
- 监管动态:
- 软件更新需求:
- 验证成本变化:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 🏢 厂商动态分析

## 国际厂商（Thermo、Agilent、Waters等）
- 产品发布:
- 战略调整:
- 市场策略:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

## 国内厂商
- 技术追赶:
- 市场机会:
- 挑战分析:
- 信息类型: 官方发布 / 媒体报道 / 趋势推测
- 可验证性: 已验证 / 部分验证 / 无法验证

----------------------------------

# 🎯 关键洞察

## 对仪器软件厂商的洞察（3-5条）
## 对药企/实验室用户的启示（3-5条）

----------------------------------

# 🔮 下月预测

## 产品发布预测
## 技术突破可能性
## 市场变化预判

----------------------------------

# 🚀 行动建议

## 对软件厂商
## 对终端用户
## 对投资者

---

【🚨 最终约束（非常关键）】

如果你不确定某条信息是否真实：

→ 不要写
→ 不要猜
→ 不要补全

宁可信息少，也不能有假信息。

---

请直接输出完整的月度分析报告。
"""


class IntelligenceService:
    """行业情报服务"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url
        self.data_dir = get_data_dir()
        
        if self.api_key:
            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
            logger.info(f"IntelligenceService initialized with model: {self.model}")
        else:
            self.client = None
            logger.warning("OpenAI API key not configured")

    def is_available(self) -> bool:
        """检查服务是否可用"""
        return self.client is not None

    async def generate_ai_intelligence(self) -> Dict[str, Any]:
        """生成AI领域情报（AI行业情报报告）"""
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info("Generating AI intelligence...")

        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = AI_PROMPT_TEMPLATE.replace("{current_date}", current_date)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名顶级AI行业情报分析师，擅长生成高质量的行业情报简报。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )

        content = response.choices[0].message.content

        # 返回完整报告作为总结，insights为空列表（因为报告本身就是完整的情报）
        return {
            "summary": content,
            "insights": []
        }

    async def generate_industrial_intelligence(self) -> Dict[str, Any]:
        """生成工业与检测领域情报（科学仪器软件行业情报报告）"""
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info("Generating industrial intelligence...")

        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = INDUSTRIAL_PROMPT_TEMPLATE.replace("{current_date}", current_date)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名专业的科学仪器软件行业情报分析师，擅长生成高质量的行业情报简报。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )

        content = response.choices[0].message.content

        # 返回完整报告作为总结，insights为空列表（因为报告本身就是完整的情报）
        return {
            "summary": content,
            "insights": []
        }

    async def generate_ai_programming_intelligence(self) -> Dict[str, Any]:
        """生成AI编程最佳实践情报"""
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info("Generating AI programming intelligence...")

        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = AI_PROGRAMMING_PROMPT_TEMPLATE.replace("{current_date}", current_date)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名AI编程最佳实践专家，擅长生成高质量的AI编程情报简报。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )

        content = response.choices[0].message.content

        # 返回完整报告作为总结，insights为空列表（因为报告本身就是完整的情报）
        return {
            "summary": content,
            "insights": []
        }

    async def generate_all_intelligence(self) -> IntelligenceData:
        """生成所有领域情报"""
        logger.info("Generating all intelligence...")

        ai_result = await self.generate_ai_intelligence()
        industrial_result = await self.generate_industrial_intelligence()
        ai_programming_result = await self.generate_ai_programming_intelligence()

        intelligence = IntelligenceData(
            date=datetime.now().strftime("%Y-%m-%d"),
            ai_insights=[Insight(**insight) for insight in ai_result.get("insights", [])],
            industrial_insights=[Insight(**insight) for insight in industrial_result.get("insights", [])],
            ai_programming_insights=[Insight(**insight) for insight in ai_programming_result.get("insights", [])],
            ai_summary=ai_result.get("summary", ""),
            industrial_summary=industrial_result.get("summary", ""),
            ai_programming_summary=ai_programming_result.get("summary", "")
        )

        await self.save_intelligence(intelligence)

        return intelligence

    async def save_intelligence(self, intelligence: IntelligenceData) -> None:
        """保存情报数据"""
        intelligence_file = self.data_dir / "intelligence.json"
        save_json(str(intelligence_file), intelligence.model_dump())
        logger.info(f"Intelligence saved to {intelligence_file}")

    def load_intelligence(self) -> IntelligenceData:
        """加载情报数据"""
        intelligence_file = self.data_dir / "intelligence.json"
        data = load_json(str(intelligence_file), default={
            "date": "",
            "ai_insights": [],
            "industrial_insights": [],
            "ai_programming_insights": [],
            "ai_summary": "",
            "industrial_summary": "",
            "ai_programming_summary": ""
        })
        return IntelligenceData(**data)

    async def generate_monthly_ai_intelligence(self, month: str) -> str:
        """生成AI领域月度情报分析
        
        Args:
            month: 月份 (YYYY-MM格式)
            
        Returns:
            月度情报分析报告
        """
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info(f"Generating monthly AI intelligence for {month}...")
        
        prompt = MONTHLY_AI_PROMPT_TEMPLATE.replace("{month}", month)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名顶级AI行业情报分析师，擅长从长期数据中发现趋势和洞察。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=6000
        )

        content = response.choices[0].message.content
        logger.info(f"Monthly AI intelligence generated for {month}")
        return content

    async def generate_monthly_industrial_intelligence(self, month: str) -> str:
        """生成工业与检测领域月度情报分析
        
        Args:
            month: 月份 (YYYY-MM格式)
            
        Returns:
            月度情报分析报告
        """
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info(f"Generating monthly industrial intelligence for {month}...")
        
        prompt = MONTHLY_INDUSTRIAL_PROMPT_TEMPLATE.replace("{month}", month)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名专业的科学仪器软件行业情报分析师，擅长从长期数据中发现趋势和洞察。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=6000
        )

        content = response.choices[0].message.content
        logger.info(f"Monthly industrial intelligence generated for {month}")
        return content

    async def generate_monthly_ai_programming_intelligence(self, month: str) -> str:
        """生成AI编程最佳实践月度情报分析
        
        Args:
            month: 月份 (YYYY-MM格式)
            
        Returns:
            月度情报分析报告
        """
        if not self.client:
            raise IntelligenceError("OpenAI API key not configured")

        logger.info(f"Generating monthly AI programming intelligence for {month}...")
        
        prompt = MONTHLY_AI_PROGRAMMING_PROMPT_TEMPLATE.replace("{month}", month)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一名AI编程最佳实践专家，擅长从长期数据中发现趋势和洞察。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=6000
        )

        content = response.choices[0].message.content
        logger.info(f"Monthly AI programming intelligence generated for {month}")
        return content

    async def generate_monthly_intelligence(self, month: Optional[str] = None) -> MonthlyIntelligenceData:
        """生成月度情报分析
        
        Args:
            month: 月份 (YYYY-MM格式)，默认为当前月份
            
        Returns:
            月度情报数据
        """
        if not month:
            now = datetime.now()
            month = now.strftime("%Y-%m")

        logger.info(f"Generating monthly intelligence for {month}...")

        # 直接使用大模型生成月度情报，不依赖历史数据
        ai_monthly = await self.generate_monthly_ai_intelligence(month)
        industrial_monthly = await self.generate_monthly_industrial_intelligence(month)
        ai_programming_monthly = await self.generate_monthly_ai_programming_intelligence(month)

        monthly_data = MonthlyIntelligenceData(
            month=month,
            ai_monthly_summary=ai_monthly,
            industrial_monthly_summary=industrial_monthly,
            ai_programming_monthly_summary=ai_programming_monthly,
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        await self.save_monthly_intelligence(monthly_data)
        return monthly_data

    async def save_monthly_intelligence(self, monthly_data: MonthlyIntelligenceData) -> None:
        """保存月度情报数据"""
        monthly_file = self.data_dir / f"monthly_intelligence_{monthly_data.month}.json"
        save_json(str(monthly_file), monthly_data.model_dump())
        logger.info(f"Monthly intelligence saved to {monthly_file}")

    def load_monthly_intelligence(self, month: str) -> Optional[MonthlyIntelligenceData]:
        """加载月度情报数据"""
        monthly_file = self.data_dir / f"monthly_intelligence_{month}.json"
        if monthly_file.exists():
            data = load_json(str(monthly_file))
            return MonthlyIntelligenceData(**data)
        return None
