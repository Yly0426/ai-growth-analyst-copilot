"""Deterministic growth, behavior, funnel, and retention metrics."""
import pandas as pd

def calculate_growth_metrics(users_df, events_df, orders_df):
    users=users_df.copy(); events=events_df.copy(); orders=orders_df.copy()
    events["event_time"]=pd.to_datetime(events.event_time); orders["order_time"]=pd.to_datetime(orders.order_time)
    paid=orders[orders.payment_status.eq("paid")]; active=events.user_id.nunique(); revenue=paid.amount.sum(); paying=paid.user_id.nunique()
    return {"total_users":len(users),"new_users":len(users),"active_users":int(active),"DAU":int(events[events.event_time.dt.date==events.event_time.dt.date.max()].user_id.nunique()),"WAU":int(events[events.event_time>=events.event_time.max()-pd.Timedelta(days=6)].user_id.nunique()),"total_orders":int(len(paid)),"total_revenue":round(float(revenue),2),"ARPU":round(float(revenue/max(len(users),1)),2),"paying_user_count":int(paying),"payment_conversion_rate":round(float(paying/max(len(users),1)),4),"average_order_value":round(float(revenue/max(len(paid),1)),2)}

def calculate_channel_metrics(users_df, events_df, orders_df):
    paid=orders_df[orders_df.payment_status.eq("paid")]; pay=paid.groupby("user_id").agg(revenue=("amount","sum")).reset_index(); merged=users_df.merge(pay,on="user_id",how="left").fillna({"revenue":0}); active=set(events_df.user_id)
    out=[]
    for channel,g in merged.groupby("channel"):
        n=len(g); paying=(g.revenue>0).sum(); out.append({"channel":channel,"new_users":n,"active_users":int(g.user_id.isin(active).sum()),"paying_users":int(paying),"revenue":round(float(g.revenue.sum()),2),"payment_conversion_rate":round(float(paying/n),4),"ARPU":round(float(g.revenue.sum()/n),2)})
    return out

def calculate_funnel(events_df):
    steps=["visit_home","view_product","add_to_cart","checkout","purchase"]; counts=[int(events_df.loc[events_df.event_name.eq(s),"user_id"].nunique()) for s in steps]
    rates=[1.0]+[round(counts[i]/max(counts[i-1],1),4) for i in range(1,len(steps))]; drops=[counts[i-1]-counts[i] for i in range(1,len(steps))]
    return {"steps":[{"step":s,"users":c,"step_conversion_rate":r} for s,c,r in zip(steps,counts,rates)],"overall_conversion_rate":round(counts[-1]/max(counts[0],1),4),"largest_drop_step":steps[drops.index(max(drops))+1]}

def calculate_retention(users_df, events_df):
    u=users_df[["user_id","signup_date","channel"]].copy(); u.signup_date=pd.to_datetime(u.signup_date).dt.normalize(); e=events_df[["user_id","event_time"]].copy(); e.event_time=pd.to_datetime(e.event_time).dt.normalize(); x=e.merge(u,on="user_id")
    def rates(frame):
        return {f"D{d}":round(float(frame.loc[(frame.event_time-frame.signup_date).dt.days.eq(d),"user_id"].nunique()/max(frame.user_id.nunique(),1)),4) for d in (1,3,7)}
    return {"overall":rates(x),"by_channel":{c:rates(g) for c,g in x.groupby("channel")}}
