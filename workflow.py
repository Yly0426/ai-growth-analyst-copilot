"""Orchestrates a traceable, shared-context growth analysis workflow."""
from data_utils import generate_data_profile, generate_quality_report
from metric_utils import calculate_growth_metrics, calculate_channel_metrics, calculate_funnel, calculate_retention
from experiment_utils import analyze_ab_test
from competitor_utils import summarize_competitor_features
from chart_utils import summarize_charts
from agents import *
from report_utils import save_json, save_markdown
def run_workflow(users_df, events_df, orders_df, experiments_df, competitors_df, user_question, bi_question):
    """Run the full AI growth analyst workflow using shared_context between stages."""
    dfs={"users":users_df,"events":events_df,"orders":orders_df,"experiments":experiments_df,"competitors":competitors_df}; c={"user_question":user_question,"bi_question":bi_question}
    c["data_profile"]=generate_data_profile(dfs); save_json("data_profile.json",c["data_profile"])
    c["quality_report"]=generate_quality_report(dfs); save_json("quality_report.json",c["quality_report"])
    c["requirement_output"]=requirement_agent(user_question,c["data_profile"])
    c["metric_output"]=metric_agent(user_question,c["data_profile"],c["requirement_output"])
    c["growth_metrics"]=calculate_growth_metrics(users_df,events_df,orders_df); save_json("growth_metrics.json",c["growth_metrics"])
    c["channel_metrics"]=calculate_channel_metrics(users_df,events_df,orders_df); c["behavior_summary"]={"core_feature_users":int(events_df.loc[events_df.event_name.eq("use_core_feature"),"user_id"].nunique())}
    c["funnel_result"]=calculate_funnel(events_df); c["retention_result"]=calculate_retention(users_df,events_df)
    c["growth_output"]=growth_agent(c["growth_metrics"],c["channel_metrics"],c["funnel_result"],c["retention_result"])
    c["experiment_result"]=analyze_ab_test(experiments_df); save_json("experiment_result.json",c["experiment_result"])
    c["bi_copilot_output"]=bi_copilot_agent(bi_question,c["growth_metrics"],c["channel_metrics"],c["funnel_result"],c["retention_result"],c["experiment_result"])
    c["competitor_result"]=summarize_competitor_features(competitors_df); save_json("competitor_result.json",c["competitor_result"])
    c["competitor_output"]=competitor_agent(c["competitor_result"]); c["dashboard_output"]=dashboard_interpreter_agent(c["growth_metrics"],c["channel_metrics"],c["funnel_result"],c["retention_result"],c["experiment_result"])
    c["monitoring_output"]=monitoring_agent(c["growth_metrics"],c["channel_metrics"],c["funnel_result"],c["retention_result"]); c["chart_summary"]=summarize_charts(c["channel_metrics"],c["funnel_result"],c["retention_result"],c["experiment_result"])
    c["insight_output"]=insight_agent(c); save_markdown("insight_output.md",c["insight_output"])
    c["review_output"]=review_agent(c["insight_output"],c); save_markdown("review_output.md",c["review_output"])
    c["final_report"]=report_agent(c); save_markdown("final_report.md",c["final_report"])
    return c
