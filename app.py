"""Streamlit single-page UI for the AI Growth Analyst Copilot."""
import streamlit as st
from pathlib import Path
from data_utils import load_csv, generate_demo_data, DATA_DIR
from workflow import run_workflow
from chart_utils import create_kpi_cards, create_growth_charts
st.set_page_config(page_title="AI Growth Analyst Copilot",layout="wide")
st.title("AI Growth Analyst Copilot")
st.caption("A simplified multi-agent workspace for product growth analysis, user behavior analysis, A/B testing, BI copilot, competitor research, and AI-generated business reports.")
with st.sidebar:
    st.header("Data & Questions")
    if st.button("加载示例数据"): generate_demo_data(); st.success("示例 CSV 已生成")
    uploaded={n:st.file_uploader(f"上传 {n}.csv",type="csv",key=n) for n in ["users","events","orders","experiments","competitors"]}
    q=st.text_area("业务问题","我想分析这个产品当前增长表现、用户转化问题，以及是否可以根据 A/B 测试结果上线新版本。")
    bq=st.text_input("BI Copilot 问题","哪一步漏斗流失最大？")
    run=st.button("Run Workflow",type="primary")
st.subheader("Workflow Overview")
st.code("Product Growth Data + Business Question → Data Profiler → Quality Checker → Requirement → Metric → Growth → Experiment → BI Copilot → Competitor → Dashboard → Monitoring → Insight → Review → Report")
if run:
    if not (DATA_DIR/"users.csv").exists(): generate_demo_data()
    data={n:load_csv(uploaded[n] or DATA_DIR/f"{n}.csv") for n in uploaded}
    with st.spinner("Agents are collaborating..."): st.session_state.ctx=run_workflow(**{f"{k}_df":v for k,v in data.items()},user_question=q,bi_question=bq)
if "ctx" not in st.session_state:
    st.info("点击侧栏“加载示例数据”，再点击 Run Workflow。")
    st.stop()
c=st.session_state.ctx
st.subheader("Agent Collaboration View")
for name in ["requirement_output","metric_output","growth_output","bi_copilot_output","competitor_output","dashboard_output","monitoring_output","insight_output","review_output","final_report"]:
    with st.expander(name.replace("_"," ").title()+" · 已完成"):
        st.write(c[name]); st.caption("输出写入 Shared Context，供下游 Agent 使用。")
with st.expander("Shared Context Used by Agents"): st.json(c)
st.subheader("KPI Dashboard"); cols=st.columns(5)
for col,(label,value) in zip(cols,create_kpi_cards(c["growth_metrics"])): col.metric(label,value)
tabs=st.tabs(["Data Profile","Quality Report","Metric System","Growth Dashboard","User Behavior","Funnel Analysis","Retention Analysis","A/B Test","BI Copilot","Competitor Research","Monitoring","Insight Agent","Review Agent","Final Report"])
content=[c["data_profile"],c["quality_report"],c["metric_output"],None,c["behavior_summary"],c["funnel_result"],c["retention_result"],c["experiment_result"],c["bi_copilot_output"],c["competitor_result"],c["monitoring_output"],c["insight_output"],c["review_output"],c["final_report"]]
for tab,item in zip(tabs,content):
    with tab:
        if item is None:
            for fig in create_growth_charts(c["channel_metrics"],c["funnel_result"],c["retention_result"],c["experiment_result"],data["orders"]): st.plotly_chart(fig,use_container_width=True)
        elif isinstance(item,str): st.markdown(item)
        else: st.json(item)
st.subheader("Insight vs Review")
l,r=st.columns(2); l.markdown(c["insight_output"]); r.markdown(c["review_output"])
st.download_button("Download Markdown Report",c["final_report"],"final_report.md","text/markdown")
