from pathlib import Path
import numpy as np,pandas as pd,sqlite3
P=Path(__file__).parent; R=P.parent
p=pd.read_csv(R/'science-v4/people.csv'); n=len(p); rows=[]
def add(w,case,v): rows.append(dict(week=w,case=case,value=float(v)))
# 03 compare additive, complementary and substitutable utility
m=p.savings_months.to_numpy(); h=p.health.to_numpy(); delta=np.exp(-m/4)*(1-np.exp(-.25))
for name,f in [('additive',np.ones(n)),('complementary',h),('substitutable',1-h)]:
 g=delta*f; add(3,name+' high/low health marginal gain',g[h>=np.quantile(h,.75)].mean()/g[h<=np.quantile(h,.25)].mean())
# 11 identical 140 minutes over 28 days; same final assessment
for decay in [.001,.01,.03]:
 for name,schedule in [('daily',np.full(28,5)),('weekly',np.tile([0,0,0,0,0,0,35],4))]:
  s=p.learning.to_numpy().copy()
  for minutes in schedule: s=(s+(1-s)*(1-np.exp(-.003*minutes)))*(1-decay)
  add(11,f'{name} decay={decay} final skill',s.mean()*100)
# 27 sensitivity to experience effect, including null and adverse
for effect in [-.05,0,.05,.15]:
 prob=.08+.2*p.learning.to_numpy(); add(27,f'experience effect={effect} months saved',np.mean(1/prob-1/(prob+effect)))
# 30 compare marginal gain rankings under different production functions
with sqlite3.connect(R/'science-v5/extensions.sqlite') as c: s=pd.read_sql_query('select * from skill',c).pivot(index='person_id',columns='skill',values='baseline').to_numpy()
for name,fn in [('arithmetic',lambda x:x.mean(1)),('geometric',lambda x:np.exp(np.log(np.maximum(x,1e-6)).mean(1))),('maximum',lambda x:x.max(1))]:
 gains=[]
 for j in range(s.shape[1]):
  t=s.copy(); t[:,j]=np.minimum(1,t[:,j]+.05); gains.append(fn(t)-fn(s))
 g=np.array(gains).T; add(30,name+' weakest skill among maximizers',np.mean(np.isclose(g[np.arange(n),s.argmin(1)],g.max(1))))
# 18 repeated network diffusion with matched edge draws
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
e=pd.read_csv(R/'science-v4/relationships.csv'); ix={v:i for i,v in enumerate(p.person_id)}; a=e.person_a.map(ix).to_numpy(); b=e.person_b.map(ix).to_numpy(); rng=np.random.default_rng(2032); out=[]
for trial in range(100):
 u=rng.random(len(a)); seeds=rng.choice(n,10,replace=False)
 for prob in [.03,.1,.2]:
  k=u<prob; graph=coo_matrix((np.ones(k.sum()),(a[k],b[k])),shape=(n,n)); _,labels=connected_components(graph,directed=False); out.append((trial,prob,np.isin(labels,labels[seeds]).sum()))
d=pd.DataFrame(out,columns=['trial','probability','reach']); d.to_csv(P/'diffusion_trials.csv',index=False)
for prob,g in d.groupby('probability'):
 for q in [.1,.5,.9]: add(18,f'p={prob} reach quantile={q}',g.reach.quantile(q))
pd.DataFrame(rows).to_csv(P/'results.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
