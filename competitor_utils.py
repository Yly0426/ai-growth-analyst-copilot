"""Small, deterministic competitor-research helpers."""
import pandas as pd
def load_competitor_data(competitors_df): return competitors_df.copy()
def build_competitor_matrix(competitors_df): return competitors_df.pivot_table(index="competitor",columns="feature",values="pricing",aggfunc="first",fill_value="—").reset_index().to_dict("records")
def summarize_competitor_features(df):
    return {"matrix":build_competitor_matrix(df),"strengths":df[["competitor","strength"]].to_dict("records"),"weaknesses":df[["competitor","weakness"]].to_dict("records"),"opportunities":["以轻量工作流整合指标、实验与可审计报告", "用监控提醒弥补竞品仅提供静态报表的不足"]}
