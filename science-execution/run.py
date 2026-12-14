import sqlite3, pandas as pd, numpy as np, networkx as nx, json, sys
from pathlib import Path
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent; out=Path(__file__).parent
c=sqlite3.connect(root/'science-v4/life.sqlite'); e=sqlite3.connect(root/'science-v5/extensions.sqlite'); q=lambda s:pd.read_sql_query(s,c); z=lambda s:pd.read_sql_query(s,e)
p=q('select * from person').set_index('person_id'); h=q('select * from history where month=120'); a=q('select * from annual_activity'); k=a[a.month==120].groupby(['person_id','mode'])[['independent','assisted']].mean().reset_index(); h=h.merge(k); v=z('select * from personal_value'); w=v.pivot(index='person_id',columns='dimension',values='weight'); b=v.pivot(index='person_id',columns='dimension',values='baseline'); results=[]
def add(week,metric,value,lim): results.append(dict(week=week,metric=metric,value=float(value),limitation=lim))
# Same baseline outcomes, differing weights: cross-person preference swap.
add(1,'SD of utility for identical mean outcome vector', (w@b.mean()).std(),'Linear utility, not observed happiness')
# Pareto dominance within each person across four modes.
count=[]
for _,g in h.groupby('person_id'):
 x=g[['cash','health','connection','independent']].to_numpy(); dom=((x[:,None]>=x[None,:]).all(2)&(x[:,None]>x[None,:]).any(2)); count.append((~dom.any(0)).sum())
add(7,'Mean nondominated alternatives',np.mean(count),'Four selected outcomes only')
t=p[['hours_learn','hours_social','hours_leisure']].sum(axis=1); add(9,'P90 minus P10 daily hours',t.quantile(.9)-t.quantile(.1),'Not all hours discretionary')
add(10,'Mean daily released hours AI-first year 10',a[(a.month==120)&(a['mode']==2)].groupby('person_id').released.sum().mean(),'Allocation fixed 35/35/30')
# Break-even: one-day task duration and overhead; exclude fees as different units.
task=z('select * from task'); base=task[task['mode']==0].set_index(['person_id','activity']).duration; tt=task[task['mode']>0].copy(); tt['saving']=tt.set_index(['person_id','activity']).index.map(base)-tt.duration-tt.setup-tt.verification; add(13,'Share alternatives with nonpositive time saving', (tt.saving<=0).mean(),'Overhead treated as daily; fees excluded')
# Group inequality in access, variance decomposition by resource quartile.
g=pd.qcut(p.resources,4,duplicates='drop') if 'resources' in p else pd.qcut(p.access,4,duplicates='drop'); x=p.digital; add(16,'Between-quartile share of digital variance',x.groupby(g,observed=True).transform('mean').var()/x.var(),'Descriptive grouping, not causal')
G=nx.from_pandas_edgelist(q('select * from relationship'),'person_a','person_b'); G.add_nodes_from(p.index); bc=nx.betweenness_centrality(G,k=100,seed=42); add(17,'Maximum approximate betweenness',max(bc.values()),'Structural bridge, not actual opportunity impact'); top=sorted(G,key=G.degree,reverse=True)[:100]; G.remove_nodes_from(top); add(22,'Largest component fraction after removing top 10% degree',len(max(nx.connected_components(G),key=len))/len(G),'Static network targeted removal')
features = ['age','resources','learning','digital','health','support','autonomy',
            'purpose','care','income','savings_months','privacy','language_barrier','access']
X = p[features]
d = np.sqrt(((X-X.mean())/X.std(ddof=0)).pow(2).mean(axis=1))
add(23,'Median standardized RMS distance from mean profile',d.median(),
    '14 named features, population SD, equal weighting. Correlated traits can overlap.')
wide=h.pivot(index='person_id',columns='mode',values='independent'); delta=wide[3]-wide[0]; add(25,'Native independent capability below human share',(delta<0).mean(),'Paired modeled outcomes, not treatment effect in real world'); add(32,'Native assisted minus independent mean', (k[k['mode']==3].assisted-k[k['mode']==3].independent).mean(),'Model-defined assisted boost')
# Skill matching: absolute shortfall rather than cosine alone.
s=z('select * from skill').pivot(index='person_id',columns='skill',values='baseline'); o=z('select * from occupation').pivot(index='occupation',columns='skill',values='requirement')[s.columns]; gaps=np.maximum(o.to_numpy()[None,:,:]-s.to_numpy()[:,None,:],0).mean(2); add(35,'Median minimum mean skill shortfall',np.median(gaps.min(1)),'Random synthetic occupation requirements; not career advice')
dec=z('select * from decision'); add(37,'Mean loss for failed decisions',dec.loc[dec.outcome==0,'loss'].mean(),'Synthetic loss units, not realized accounting'); add(38,'Forecast Brier score',np.mean((dec.forecast-dec.outcome)**2),'Generated forecast; not independently trained'); add(38,'Constant 0.5 Brier score',np.mean((.5-dec.outcome)**2),'Fixed benchmark')
# Sequential stopping with realized net offer values, random arrival order assumption not needed for empirical policy comparison.
off=z('select * from opportunity order by person_id,month,offer'); vals=(off.value-off.cost).to_numpy().reshape(-1,12); rates=[]
for r in range(12):
 chosen=np.full(len(vals),11) if r else np.zeros(len(vals),int)
 if r:
  mask=vals[:,r:]>vals[:,:r].max(1)[:,None]; chosen=np.where(mask.any(1),r+mask.argmax(1),11)
 rates.append(np.mean(vals[np.arange(len(vals)),chosen]==vals.max(1)))
add(41,'Best tested initial rejection count',np.argmax(rates),'In-sample policy selection; no recall; forced final offer'); add(41,'Best tested success rate',max(rates),'In-sample; needs held-out test')
pd.DataFrame(results).to_csv(out/'results.csv',index=False); print(pd.DataFrame(results).to_string(index=False)); print('weeks',len(set(r['week'] for r in results)))
