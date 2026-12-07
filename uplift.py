"""Holdout policy evaluation with equal propensity conditional on chosen arms."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
import pandas as pd
from common import save,top_indices
from hillstrom import ingest,ARMS,FEATURES

def ipw_signal(y,t,p=.5):
    if not 0<p<1: raise ValueError("propensity must be between zero and one")
    return y*(t/p-(1-t)/(1-p))
def evaluate(s,signal):
    s=np.asarray(s)
    # Aggregate at tied score thresholds to avoid Qini dependence on tie order.
    curve=pd.DataFrame({"score":s,"effect":signal}).groupby("score").effect.agg(["sum","size"]).sort_index(ascending=False)
    frac=np.r_[0,curve["size"].cumsum()/len(s)]
    gain=np.r_[0,curve["sum"].cumsum()/len(s)]
    out={"qini_area":float(np.trapezoid(gain-frac*gain[-1],frac)),"budget_scenarios":[]}
    for f in [.05,.10,.20,.30,.5]:
        idx=top_indices(s,f)
        picked=np.zeros(len(s))
        picked[idx]=1
        v=picked*signal
        # Paired comparison to sending independently to share f of the population.
        delta=(picked-picked.mean())*signal
        ci=1.96*delta.std(ddof=1)/np.sqrt(len(s))
        out["budget_scenarios"].append({"capacity":f,"incremental_visits_per_1000_eligible":1000*v.mean(),
                 "increment_vs_random_per_1000":1000*delta.mean(),
                 "approx_95ci_vs_random":[1000*(delta.mean()-ci),1000*(delta.mean()+ci)]})
    return out
def main():
    raw,p=ingest()
    d=raw[raw.segment.isin(ARMS)].sample(frac=1,random_state=11).copy()
    x=pd.get_dummies(d[FEATURES])
    t=d.segment.eq(ARMS[0]).astype(int).to_numpy()
    y=d.visit.to_numpy()
    tr,te=train_test_split(np.arange(len(d)),test_size=.35,random_state=31,stratify=t)
    models=[HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=9,min_samples_leaf=120,random_state=73).fit(x.iloc[tr[t[tr]==j]],y[tr[t[tr]==j]]) for j in [0,1]]
    p0,p1=[m.predict_proba(x.iloc[te])[:,1] for m in models]
    effect=ipw_signal(y[te],t[te])
    save({"source":p,"estimand":"incremental site visits in two weeks for men's email versus no email","selected_arms":ARMS,"holdout_n":len(te),"holdout_treatment_rate":t[te].mean(),"holdout_overall_ipw_lift":effect.mean(),
          "methods":{"t_learner":evaluate(p1-p0,effect),"response_model":evaluate(p1,effect),"random_rank":evaluate(np.random.default_rng(77).random(len(te)),effect)},"monitoring":["preserve randomized holdout; track assignment compliance, contact caps and offer costs","monitor calibration by randomized arm and policy value with clustered uncertainty for any repeat exposures"]})
if __name__=="__main__": main()
