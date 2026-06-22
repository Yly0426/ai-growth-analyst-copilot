"""Plotly figures and compact chart facts for agents, never raw CSVs."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
def create_kpi_cards(m): return [("用户数",m["total_users"]),("活跃用户",m["active_users"]),("总收入",f"¥{m['total_revenue']:,.2f}"),("ARPU",f"¥{m['ARPU']:,.2f}"),("付费转化",f"{m['payment_conversion_rate']:.1%}")]
def create_growth_charts(channel_metrics,funnel,retention,experiment,orders_df):
    c=pd.DataFrame(channel_metrics); steps=pd.DataFrame(funnel["steps"]); r=pd.DataFrame([{"day":k,"rate":v} for k,v in retention["overall"].items()]); ab=pd.DataFrame({"group":["control","treatment"],"conversion":[experiment["control_conversion_rate"],experiment["treatment_conversion_rate"]]})
    return [px.bar(c,x="channel",y="new_users",title="渠道新增用户"),px.bar(c,x="channel",y="payment_conversion_rate",title="渠道付费转化率"),go.Figure(go.Funnel(y=steps.step,x=steps.users,title="漏斗转化")),px.bar(r,x="day",y="rate",title="D1 / D3 / D7 留存"),px.bar(ab,x="group",y="conversion",title="A/B 转化率对比"),px.histogram(orders_df,x="amount",title="订单金额分布")]
def summarize_charts(channel_metrics,funnel,retention,experiment):
    c=max(channel_metrics,key=lambda x:x["payment_conversion_rate"])
    return {"best_conversion_channel":c["channel"],"best_conversion_rate":c["payment_conversion_rate"],"largest_funnel_drop":funnel["largest_drop_step"],"retention":retention["overall"],"experiment_uplift":experiment["absolute_uplift"]}
