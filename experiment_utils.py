"""Transparent two-proportion A/B testing with scipy."""
import math
from scipy.stats import norm

def analyze_ab_test(experiments_df):
    """Compute a two-proportion z-test; p-value assesses conversion-rate difference."""
    g=experiments_df.groupby("group").agg(users=("user_id","nunique"),conversions=("converted","sum"),revenue=("revenue","sum")); c,t=g.loc["control"],g.loc["treatment"]; p1=c.conversions/c.users; p2=t.conversions/t.users; pooled=(c.conversions+t.conversions)/(c.users+t.users); se=math.sqrt(pooled*(1-pooled)*(1/c.users+1/t.users)); z=(p2-p1)/se if se else 0; p=2*(1-norm.cdf(abs(z))); diff=p2-p1; ci_se=math.sqrt(p1*(1-p1)/c.users+p2*(1-p2)/t.users)
    return {"control_users":int(c.users),"treatment_users":int(t.users),"control_conversion_rate":round(float(p1),4),"treatment_conversion_rate":round(float(p2),4),"absolute_uplift":round(float(diff),4),"relative_uplift":round(float(diff/max(p1,1e-9)),4),"p_value":round(float(p),5),"confidence_interval_95":[round(float(diff-1.96*ci_se),4),round(float(diff+1.96*ci_se),4)],"revenue_per_user":{"control":round(float(c.revenue/c.users),2),"treatment":round(float(t.revenue/t.users),2)},"sample_note":"样本量偏小，结论仅供探索" if min(c.users,t.users)<100 else "样本量满足基础探索分析"}
