"""Loading, profiling, quality checks, and deterministic demo data generation."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"

def load_csv(path_or_uploaded_file):
    """Load a CSV path or Streamlit uploaded file with date parsing left explicit."""
    return pd.read_csv(path_or_uploaded_file)

def generate_demo_data(seed=42):
    """Create small synthetic growth datasets so the app works out of the box."""
    rng = np.random.default_rng(seed); DATA_DIR.mkdir(exist_ok=True)
    n = 180; ids = [f"U{i:03d}" for i in range(1, n + 1)]
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 21, n), unit="D")
    users = pd.DataFrame({"user_id": ids, "signup_date": dates.date, "channel": rng.choice(["organic","paid_ads","referral","social","search"], n, p=[.28,.25,.17,.15,.15]), "city": rng.choice(["Shanghai","Beijing","Shenzhen","Hangzhou"],n), "device":rng.choice(["iOS","Android","Web"],n), "user_segment":rng.choice(["new","returning","high_intent"],n)})
    rows=[]; eid=1
    steps=[("visit_home","/home",1.0),("view_product","/product",.82),("add_to_cart","/cart",.55),("checkout","/checkout",.43),("purchase","/success",.32),("use_core_feature","/feature",.50)]
    for uid, signup in zip(ids, dates):
        for name,page,p in steps:
            if rng.random() < p:
                rows.append([f"E{eid:04d}",uid, signup+pd.Timedelta(days=int(rng.integers(0,10)),hours=int(rng.integers(24))),name,page,f"S{uid}-{eid}"]); eid+=1
    # Keep every demo CSV intentionally small (100-300 rows) for easy inspection.
    events=pd.DataFrame(rows,columns=["event_id","user_id","event_time","event_name","page","session_id"]).sample(n=300,random_state=seed).reset_index(drop=True)
    purchasers=events.loc[events.event_name.eq("purchase"),"user_id"].unique()
    # Multiple orders per purchaser are plausible and guarantee a compact 120-row order table.
    order_users=rng.choice(purchasers,size=120,replace=True)
    orders=pd.DataFrame([[f"O{i:04d}",u, pd.Timestamp("2025-01-10")+pd.Timedelta(days=int(rng.integers(20))),round(float(rng.gamma(2,35)),2),"paid"] for i,u in enumerate(order_users,1)],columns=["order_id","user_id","order_time","amount","payment_status"])
    groups=rng.choice(["control","treatment"],n); base=np.where(groups=="treatment",.35,.28)
    converted=(rng.random(n)<base).astype(int)
    experiments=pd.DataFrame({"user_id":ids,"experiment_name":"checkout_copy_v1","group":groups,"converted":converted,"revenue":np.round(converted*rng.gamma(2,32,n),2)})
    base_competitors=[["Orbitly","Funnel analytics","Freemium","SMB teams","Simple setup","Limited monitoring"],["PulseBoard","Experiment reports","Paid","Growth teams","Strong templates","Less flexible"],["MetricFox","Retention cohorts","Paid","Product analysts","Deep cohorts","Complex UI"]]
    competitors=pd.DataFrame(base_competitors*40,columns=["competitor","feature","pricing","target_user","strength","weakness"])
    for name,df in {"users":users,"events":events,"orders":orders,"experiments":experiments,"competitors":competitors}.items(): df.to_csv(DATA_DIR/f"{name}.csv",index=False)
    return {"users":users,"events":events,"orders":orders,"experiments":experiments,"competitors":competitors}

def generate_data_profile(dfs):
    """Return JSON-safe field portraits, including numeric and date diagnostics."""
    result={}
    for table,df in dfs.items():
        cols=[]
        for c in df.columns:
            s=df[c]; item={"table_name":table,"column_name":c,"inferred_type":str(s.dtype),"missing_count":int(s.isna().sum()),"missing_rate":round(float(s.isna().mean()),4),"unique_count":int(s.nunique(dropna=True)),"sample_values":[str(x) for x in s.dropna().head(3).tolist()]}
            if pd.api.types.is_numeric_dtype(s): item["numeric_stats"]={k:round(float(v),3) for k,v in {"mean":s.mean(),"median":s.median(),"min":s.min(),"max":s.max(),"std":s.std()}.items()}
            if "date" in c or "time" in c: item["date_parse_rate"]=round(float(pd.to_datetime(s,errors="coerce").notna().mean()),3)
            cols.append(item)
        result[table]={"rows":len(df),"columns":cols}
    return result

def generate_quality_report(dfs):
    """Run transparent missing, duplicate, IQR, date, ID and foreign-key checks."""
    report={"tables":{},"relations":[]}
    for name,df in dfs.items():
        issues=[]
        if df.isna().any().any(): issues.append({"type":"missing_values","columns":df.columns[df.isna().any()].tolist()})
        if df.duplicated().any(): issues.append({"type":"duplicate_rows","count":int(df.duplicated().sum())})
        for c in df.select_dtypes(include="number"):
            q1,q3=df[c].quantile([.25,.75]); count=((df[c]<q1-1.5*(q3-q1))|(df[c]>q3+1.5*(q3-q1))).sum()
            if count: issues.append({"type":"iqr_outliers","column":c,"count":int(count)})
        for c in df.columns:
            if "date" in c or "time" in c:
                bad=int(pd.to_datetime(df[c],errors="coerce").isna().sum())
                if bad: issues.append({"type":"date_parse_failures","column":c,"count":bad})
            if c.endswith("_id") and df[c].duplicated().any() and c not in ("user_id",): issues.append({"type":"possible_id_duplicates","column":c,"count":int(df[c].duplicated().sum())})
        report["tables"][name]={"status":"warning" if issues else "pass","issues":issues,"high_cardinality":[c for c in df if df[c].nunique()/max(len(df),1)>.9]}
    users=set(dfs["users"].user_id.astype(str))
    for table in ("events","orders","experiments"):
        if table in dfs: report["relations"].append({"table":table,"orphan_user_ids":int((~dfs[table].user_id.astype(str).isin(users)).sum())})
    return report
