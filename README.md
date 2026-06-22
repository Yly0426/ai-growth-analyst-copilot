# AI Growth Analyst Copilot ✨

一个能在本地跑起来的 Streamlit 小工作台：Pandas / scipy 负责认真算数，多个 AI Agent 负责“看懂数据以后说人话” ( •̀ ω •́ )✧

它不是号称无所不能的商业平台，而是一个完整、可追踪、可审阅的产品增长分析 Demo：从数据质量、指标、漏斗、留存、A/B 实验，一路走到竞品研究和 Markdown 报告。

## Project Background & Goal

面向互联网产品增长场景：加载结构化用户、行为、订单、实验和竞品数据，产出字段画像、质检、指标、看板、BI 问答和审慎的 Markdown 报告。底层工作流也可以扩展到其他结构化业务数据。先把这一版跑顺，再慢慢长大 🌱

## Why This Project Fits AI Product / Growth Analyst Roles

覆盖产品/业务/增长分析、用户行为、漏斗和留存、A/B 测试、竞品研究、指标体系、业务看板与可视化；AI 用于需求拆解、解释、推荐、报告、看板解读和监控，Pandas 负责确定性取数与计算。

## Multi-Agent Workflow & Shared Context

`Data Profiler → Quality Checker → Requirement → Metric → Growth → Experiment → BI → Competitor → Dashboard → Monitoring → Insight → Review → Report`。

每步把结果写入 `shared_context`，后续 Agent 读取前序结果；`outputs/` 同时保存关键 JSON/Markdown，方便复盘“它到底是怎么得出这个结论的”。Agent 都是真实 Python 函数，共用 `call_llm()`，不会让模型生成后直接执行代码或 SQL —— 安全感要有一点点嘛。

## Analysis Scope

- 增长指标：用户、活跃、DAU/WAU、订单、收入、ARPU、付费率、客单价及渠道拆分。
- 用户行为：核心功能使用人数；漏斗：访问到购买及最大流失点；留存：D1/D3/D7 和渠道留存。
- A/B：两比例 z 检验、uplift、p-value、95% CI、每用户收入及小样本提醒。
- BI Copilot：只映射到已有分析结果，支持渠道转化、漏斗、留存、实验和收入问题，不生成/执行 SQL。
- Dashboard & Monitoring：Plotly 六类图表；规则检查低渠道转化、低漏斗转化、留存衰减和低付费率。

## Tech Stack

Python, Streamlit, Pandas, NumPy, Plotly, scipy, python-dotenv, OpenAI-compatible API（OpenAI 或 DeepSeek）。

## How to Run

```bash
cd E:\ai-growth-analyst-copilot
pip install -r requirements.txt
streamlit run app.py
```

首次进入页面，点击“加载示例数据”后点击 `Run Workflow`。项目会自动生成每张 100–300 行左右的合成 CSV；也可以在侧栏分别上传自己的 CSV。两下点击，开始看数据讲故事 📊

## Environment Variables

复制 `.env.example` 为 `.env`，填入：

```env
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

DeepSeek 使用兼容 endpoint 和模型名即可。没有 API Key 时，`call_llm()` 返回结构化的本地演示说明，所有确定性计算、图表、工作流和报告仍可正常运行。

## Smoke Check

启动 Streamlit 后确认：示例数据可加载；字段画像、质检、Agent Collaboration View、Shared Context、KPI、漏斗、留存、A/B、BI、竞品、监控、Insight/Review 和 Markdown 下载均出现。无 API Key 时页面不应崩溃。

## Current Limitations

这是合成数据 Demo，不是已经上线的生产商业平台；留存是简化的事件回访口径，A/B 未覆盖分层/多重检验，竞品数据为虚构样例。真要上生产，还要补上真实数据治理、权限和实验设计——别急，先把地基打好 (ง •_•)ง

## Resume Description

### AI Agent 协同的产品增长分析工作台｜Python / Pandas / Streamlit / LLM API

- 设计多 Agent 协同增长分析链路，以 Shared Context 串联字段画像、质检、需求拆解、指标体系、洞察与审稿，并在 Streamlit 可视化完整传递过程。
- 使用 Pandas 构建用户增长、渠道、行为、漏斗、D1/D3/D7 留存、收入及业务看板指标，保证确定性计算可复核。
- 基于 scipy 实现 A/B 两比例 z 检验，输出 uplift、p-value、95% 置信区间与样本量提醒，支持审慎上线建议。
- 实现安全 BI Copilot、竞品功能矩阵、看板解读和规则式数据监控；LLM 专注需求拆解、解释、推荐、总结和审稿，不执行模型生成代码。
- 封装 OpenAI/DeepSeek 兼容调用与无 Key fallback 模式，自动生成 Markdown 分析报告，便于 AI 数据分析、产品分析和增长分析岗位展示。
