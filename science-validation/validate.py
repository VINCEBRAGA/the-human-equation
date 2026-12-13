import sqlite3, numpy as np, pandas as pd, json, sys
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import GroupShuffleSplit
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent; out=Path(__file__).parent
c=sqlite3.connect(root/'science-v4/life.sqlite'); e=sqlite3.connect(root/'science-v5/extensions.sqlite'); q=lambda s:pd.read_sql_query(s,c); z=lambda s:pd.read_sql_query(s,e)
r=np.random.default_rng(42); results=[]
def add(w,m,v,lim): results.append(dict(week=w,metric=m,value=float(v),limitation=lim))
d=z('select * from decision'); tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.3,random_state=42).split(d,groups=d.person_id)); train=d.iloc[tr]; test=d.iloc[te]; model=LogisticRegression().fit(train[['prior','evidence']],train.outcome); pred=model.predict_proba(test[['prior','evidence']])[:,1]; base=train.outcome.mean();
for name,p in [('generated forecast',test.forecast),('trained logistic',pred),('training prevalence',np.full(len(test),base))]: add(38,name+' held-out Brier',brier_score_loss(test.outcome,p),'Held-out people; synthetic outcome generator')
for name,p in [('forecast threshold',test.forecast>=.5),('logistic threshold',pred>=.5),('always majority',np.full(len(test),base>=.5)),('evidence sign',test.evidence>=0)]: add(43,name+' accuracy',np.mean(p==test.outcome),'Held-out people; no distribution shift tested')
o=z('select * from opportunity order by person_id,month,offer'); vals=(o.value-o.cost).to_numpy().reshape(-1,12); idx=r.permutation(len(vals)); trainv=vals[idx[:700]]; testv=vals[idx[700:]]
def rate(v,k):
 if k==0: chosen=np.zeros(len(v),int)
 else:
  mask=v[:,k:]>v[:,:k].max(1)[:,None]; chosen=np.where(mask.any(1),k+mask.argmax(1),11)
 return np.mean(v[np.arange(len(v)),chosen]==v.max(1))
k=max(range(12),key=lambda k:rate(trainv,k)); add(41,'Training selected rejection count',k,'700 people'); add(41,'Held-out success',rate(testv,k),'300 people; forced final choice'); add(41,'First offer success',rate(testv,0),'Same held-out people')
t=z('select * from task'); b=t[t['mode']==0].set_index(['person_id','activity']).duration; t=t[t['mode']>0].copy(); gross=t.set_index(['person_id','activity']).index.map(b)-t.duration
for days in [1,5,20,100]: add(13,f'Nonpositive saving, setup amortized {days} days',np.mean(gross-t.setup/days-t.verification<=0),'Verification daily; fees excluded')
a=q('select * from annual_activity'); g=a.groupby(['person_id','mode','month'])[['independent','assisted']].mean().reset_index(); wide=g[g.month==120].pivot(index='person_id',columns='mode',values='independent'); delta=wide[3]-wide[0]; boot=np.array([r.choice(delta,len(delta),replace=True).mean() for _ in range(1000)]); add(25,'Native minus human mean',delta.mean(),'Synthetic paired contrast'); add(25,'Bootstrap mean lower 2.5%',np.quantile(boot,.025),'Conditional on fixed generator; ignores network dependence'); add(25,'Bootstrap mean upper 97.5%',np.quantile(boot,.975),'Conditional on fixed generator; ignores network dependence'); g.groupby(['mode','month'])[['independent','assisted']].mean().to_csv(out/'capability_trajectories.csv')
pd.DataFrame(results).to_csv(out/'validation_results.csv',index=False); print(pd.DataFrame(results).to_string(index=False))
