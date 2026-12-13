from pathlib import Path
import numpy as np,pandas as pd,sqlite3
root=Path(__file__).resolve().parents[1]; out=Path(__file__).parent
p=pd.read_csv(root/'science-v4/people.csv'); c=sqlite3.connect(root/'science-v5/extensions.sqlite'); w=pd.read_sql_query('select * from personal_value',c).pivot(index='person_id',columns='dimension',values='weight').to_numpy(); ws=np.sort(w,axis=1)[:,::-1]; rows=[]
def add(week,scenario,metric,value): rows.append(dict(week=week,scenario=scenario,metric=metric,value=float(value)))
for h in [0,.02,.08,.15,.25]:
 g=np.stack([ws[:,:k].sum(1)*(-np.expm1(-max(0,1/k-h))) for k in range(1,8)],1); k=g.argmax(1)+1
 add(6,f'overhead={h}','median optimal goals',np.median(k)); add(6,f'overhead={h}','share choosing one',np.mean(k==1))
def queue(a,b):
 d=np.zeros(len(a)); prev=0
 for i in range(len(a)): prev=d[i]=max(a[i],prev)+b[i]
 return d
for load in [.6,.8,.95]:
 for k in [1,5,10]:
  vals=[]
  for seed in range(20):
   r=np.random.default_rng(seed); a=np.cumsum(r.exponential(1,1000)); s=r.exponential(.8,1000); t=r.exponential(load,1000); d=queue(a,s*.5); release=np.repeat([d[min(i+k-1,len(d)-1)] for i in range(0,len(d),k)],k)[:len(d)]; vals.append(np.mean(queue(release,t)-a))
  add(12,f'downstream mean={load}; batch={k}','mean delay across 20 seeds',np.mean(vals))
features='age resources learning digital health support autonomy purpose care income savings_months privacy language_barrier access'.split(); z=(p[features]-p[features].mean())/p[features].std(ddof=0); base=np.sqrt((z*z).mean(axis=1));
for f in ['none']+features:
 a=z if f=='none' else z.drop(columns=f); d=np.sqrt((a*a).mean(axis=1)); add(23,f'exclude={f}','median distance',np.median(d)); add(23,f'exclude={f}','rank correlation with full profile',base.corr(d,method='spearman'))
pd.DataFrame(rows).to_csv(out/'robustness.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
