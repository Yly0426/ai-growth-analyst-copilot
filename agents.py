"""Runnable agents sharing one optional LLM gateway and safe local fallbacks."""
import os, json
from dotenv import load_dotenv
from prompts import prompt
load_dotenv()
def call_llm(prompt_text: str) -> str:
    """Call OpenAI-compatible APIs when configured; otherwise return useful demo text."""
    key=os.getenv("OPENAI_API_KEY") or os.getenv("DEEPSEEK_API_KEY")
    if not key: return "**本地演示模式**：未配置 API Key。本结论由确定性指标与预设审慎模板生成；请结合样本、口径和业务背景复核。"
    try:
        from openai import OpenAI
        client=OpenAI(api_key=key,base_url=os.getenv("OPENAI_BASE_URL","https://api.openai.com/v1"))
        return client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),messages=[{"role":"user","content":prompt_text}],temperature=.2).choices[0].message.content
    except Exception as exc: return f"**LLM 降级模式**：接口暂不可用（{type(exc).__name__}），以下仅使用本地确定性结果。"
def _agent(role, task, payload): return call_llm(prompt(role,task,json.dumps(payload,ensure_ascii=False,default=str)[:8000]))
def requirement_agent(question, profile): return _agent("需求拆解 Agent",f"将问题拆为业务目标、核心问题、表、路径、风险：{question}",profile)
def metric_agent(question, profile, requirement): return _agent("指标 Agent",f"设计北极星及拉新、激活、留存、转化、收入指标：{question}",{"profile":profile,"requirement":requirement})
def growth_agent(growth, channel, funnel, retention): return _agent("增长 Agent","解释增长、渠道、漏斗、留存，并给出优先方向",{"growth":growth,"channel":channel,"funnel":funnel,"retention":retention})
def experiment_agent(result): return _agent("实验 Agent","基于 p-value、样本量和置信区间审慎判断是否上线",result)
def bi_copilot_agent(question,growth,channel,funnel,retention,experiment):
    q=question.lower(); supported=["渠道转化","漏斗","留存","ab","收入","显著"]
    if not any(x in q for x in supported): return "识别类型：未支持。当前可问：哪个渠道转化最高、哪一步漏斗流失最大、哪个渠道留存最好、A/B 是否显著、收入表现如何。"
    return _agent("BI Copilot Agent",f"安全地映射问题到已有结果，不生成或执行 SQL：{question}",{"growth":growth,"channel":channel,"funnel":funnel,"retention":retention,"experiment":experiment})
def competitor_agent(result): return _agent("竞品 Agent","基于功能矩阵总结差异、机会、优先级与风险",result)
def dashboard_interpreter_agent(growth,channel,funnel,retention,experiment): return _agent("看板解读 Agent","指出核心变化、异常、可能原因与追踪指标",{"growth":growth,"channel":channel,"funnel":funnel,"retention":retention,"experiment":experiment})
def monitoring_agent(growth,channel,funnel,retention):
    alerts=[]; avg=sum(x["payment_conversion_rate"] for x in channel)/max(len(channel),1)
    alerts += [f"{x['channel']} 转化率低于渠道均值" for x in channel if x["payment_conversion_rate"]<avg*.7]
    alerts += [f"漏斗 {x['step']} 步骤转化低于 50%" for x in funnel["steps"][1:] if x["step_conversion_rate"]<.5]
    if retention["overall"]["D7"] < retention["overall"]["D1"]*.4: alerts.append("D7 留存低于 D1 的 40%")
    if growth["payment_conversion_rate"]<.05: alerts.append("整体付费转化率低于 5%")
    return {"rule_alerts":alerts or ["未触发预设异常规则"],"agent_interpretation":_agent("监控 Agent","解释以下规则告警，不主张因果",{"alerts":alerts})}
def insight_agent(ctx): return _agent("洞察 Agent","整合输入生成发现、机会、产品/运营/实验建议；证据不足须说明",{k:ctx.get(k) for k in ["growth_metrics","funnel_result","retention_result","experiment_result","chart_summary","monitoring_output"]})
def review_agent(insight,ctx): return _agent("审稿 Agent","检查证据链、因果误用、质量、口径、显著性、样本量，并给更谨慎表述",{"insight":insight,"quality":ctx.get("quality_report"),"experiment":ctx.get("experiment_result")})
def report_agent(ctx):
    """Generate a useful deterministic report in fallback mode, or ask the configured LLM."""
    if not (os.getenv("OPENAI_API_KEY") or os.getenv("DEEPSEEK_API_KEY")):
        g,f,r,e=ctx["growth_metrics"],ctx["funnel_result"],ctx["retention_result"],ctx["experiment_result"]
        return f"""# 产品增长分析报告（本地演示模式）

## 项目背景
基于模拟互联网产品增长数据完成可审计分析；未配置 API Key，因此文本结论采用确定性结果与审慎模板。

## 数据说明与指标体系
覆盖用户、事件、订单、实验与虚构竞品数据。指标包括拉新、活跃、转化、收入、漏斗与留存。

## 核心 KPI 看板摘要
- 总用户：{g['total_users']}；活跃用户：{g['active_users']}；总收入：¥{g['total_revenue']:.2f}
- ARPU：¥{g['ARPU']:.2f}；付费转化率：{g['payment_conversion_rate']:.1%}

## 用户行为、漏斗与留存
核心功能使用用户：{ctx['behavior_summary']['core_feature_users']}。整体漏斗转化率为 {f['overall_conversion_rate']:.1%}，最大流失点位于 **{f['largest_drop_step']}**。D1/D3/D7 留存分别为 {r['overall']['D1']:.1%}/{r['overall']['D3']:.1%}/{r['overall']['D7']:.1%}。

## A/B 测试分析
实验组相对对照组绝对 uplift 为 {e['absolute_uplift']:.1%}，p-value 为 {e['p_value']:.5f}，95% CI 为 {e['confidence_interval_95']}。{e['sample_note']}；请不要仅凭单一显著性结果直接推断长期因果收益。

## BI Copilot 问答、竞品与监控
BI 问题回答：{ctx['bi_copilot_output']}

监控规则：{'；'.join(ctx['monitoring_output']['rule_alerts'])}。竞品机会：{'；'.join(ctx['competitor_result']['opportunities'])}。

## AI 洞察与 Review Agent 审核
洞察：{ctx['insight_output']}

审核：{ctx['review_output']}

## 最终结论与下一步建议
优先定位 {f['largest_drop_step']} 前后的体验、按渠道拆解转化与留存、补充实验护栏指标，并在样本和实验周期足够时复核 A/B 结论。上述结果来自模拟数据，仅用于方法演示。
"""
    return _agent("报告 Agent","生成最终 Markdown：背景、数据、指标、KPI、行为、漏斗、留存、A/B、BI、竞品、监控、洞察、审稿、结论、下一步",ctx)
