import sqlite3,pandas as pd,numpy as np,networkx as nx
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent; out=Path(__file__).parent
c=sqlite3.connect(root/'science-v4/life.sqlite'); e=sqlite3.connect(root/'science-v5/extensions.sqlite'); q=lambda s:pd.read_sql_query(s,c); z=lambda s:pd.read_sql_query(s,e)
p=q('select * from person').set_index('person_id').sort_index(); v=z('select * from personal_value'); w=v.pivot(index='person_id',columns='dimension',values='weight'); b=v.pivot(index='person_id',columns='dimension',values='baseline'); rows=[]
def add(i,m,x,kind,lim): rows.append(dict(week=i,metric=m,value=float(x),type=kind,limitation=lim))
# Local perturbations in normalized outcomes, not interventions.
g=w*np.minimum(.1,1-b); weak=b.idxmin(axis=1); best=g.idxmax(axis=1)
add(5,'Weakest dimension differs from highest utility gain',(weak!=best).mean(),'counterfactual','Equal feasible 0.1 improvement; not intervention efficacy')
# Equal budget vs allocation to highest weighted feasible outcome.
add(8,'Mean gain ratio targeted vs equal allocation',g.max(axis=1).mean()/(w*np.minimum(.1/7,1-b)).sum(axis=1).mean(),'counterfactual','Linear utility; equal total normalized improvement budget')
# nearest neighbors across communities using standardized baseline dimensions
from sklearn.metrics import pairwise_distances
X=(b-b.mean())/b.std(); D=pairwise_distances(X); np.fill_diagonal(D,np.inf); near=D.argmin(1); comm=p.loc[b.index,'community'].to_numpy(); add(20,'Nearest profile in different community',(comm!=comm[near]).mean(),'descriptive','Similarity in seven proxies, not interpersonal compatibility')
# privacy constraint on positive time alternatives
T=z('select * from task'); base=T[T['mode']==0].set_index(['person_id','activity']).duration; T['net']=T.set_index(['person_id','activity']).index.map(base)-T.duration-T.setup/20-T.verification
A=T[T['mode']>0]; add(45,'Correlation privacy preference and modeled privacy cost',A.merge(p[['privacy']],left_on='person_id',right_index=True)[['privacy','privacy_cost']].corr().iloc[0,1],'descriptive','Cost is explicitly generated from privacy; not revealed preference')
# optimize time with optional privacy ceiling, including human baseline
idx=['person_id','activity']; free=T.groupby(idx).net.max(); limited=T[T.privacy_cost<=.1].groupby(idx).net.max(); add(50,'Mean daily time gain forgone with privacy ceiling 0.1',(free-limited).groupby(level=0).sum().mean(),'counterfactual','Arbitrary privacy ceiling; setup spread over 20 days; fees excluded')
choice=T.loc[T.groupby(idx).net.idxmax()]; mixed=choice.groupby('person_id')['mode'].nunique(); add(51,'Share selecting multiple modes across activities',(mixed>1).mean(),'counterfactual','Time-only separable optimization; no longitudinal feedback or monetary cost')
# illustrative Bayesian update with explicit assumed likelihood ratio
D=z('select * from decision'); prior=D.prior.clip(.0001,.9999); post=1/(1+np.exp(-(np.log(prior/(1-prior))+D.evidence))); add(39,'Mean absolute belief update',(post-prior).abs().mean(),'demonstration','Assumed log likelihood ratio equals evidence; not calibrated likelihood')
# option value of rejecting negative net offers, ignoring waiting cost
O=z('select * from opportunity'); net=O.value-O.cost; add(42,'Mean payoff improvement from right to decline',(-net).clip(lower=0).mean(),'counterfactual','Immediate accept versus decline; not priced real option; no waiting cost')
# compare personalized weights against population mean on hypothetical equal increments
personal=g.idxmax(axis=1); agent=(np.minimum(.1,1-b)*w.mean()).idxmax(axis=1); add(49,'Share of different recommended dimensions',(personal!=agent).mean(),'counterfactual','Agent uses population average weights; hypothetical equal increments')
# explicit learning recurrence: five minutes daily, arbitrary rate
s=p.learning.to_numpy(); a=s.copy(); d=s.copy()
for day in range(365):
 a+=.001*(1-a)
 if day%7==0: d+=.007*(1-d)
add(11,'Mean daily minus weekly practice capability',np.mean(a-d),'demonstration','Assumed linear practice response; 53 weekly sessions vs 365 daily; no forgetting')
# independent uniform outcome inputs, analytic first-order Sobol for additive utility
S=w.pow(2).div(w.pow(2).sum(axis=1),axis=0); add(4,'Mean largest first-order Sobol index',S.max(axis=1).mean(),'demonstration','Independent uniform normalized outcomes; analytic additive utility, not generator parameter sensitivity')
pd.DataFrame(rows).to_csv(out/'results.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
