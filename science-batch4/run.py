import numpy as np,pandas as pd,sqlite3,networkx as nx
from pathlib import Path
root=Path(__file__).resolve().parent.parent; out=Path(__file__).parent
c=sqlite3.connect(root/'science-v4/life.sqlite'); e=sqlite3.connect(root/'science-v5/extensions.sqlite'); q=lambda s:pd.read_sql_query(s,c); z=lambda s:pd.read_sql_query(s,e)
p=q('select * from person order by person_id').set_index('person_id'); r=np.random.default_rng(2030); rows=[]
def add(w,m,x,lim): rows.append(dict(week=w,metric=m,value=float(x),type='assumption-driven demonstration',limitation=lim))
# 06: concave gains with fixed per-goal startup overhead
w=z('select * from personal_value').pivot(index='person_id',columns='dimension',values='weight').to_numpy(); ws=np.sort(w,axis=1)[:,::-1]
g=np.stack([ws[:,:k].sum(1)*(1-np.exp(-max(0,1/k-.08))) for k in range(1,8)],1); add(6,'Median optimal number of goals',np.median(g.argmax(1)+1),'Unit budget; concave response; 0.08 overhead per goal')
# 12: tandem queue, identical arrivals and service draws
arr=np.cumsum(r.exponential(1,1000)); s=r.exponential(.8,1000); t=r.exponential(.95,1000)
def queue(a,b):
 d=np.zeros(len(a)); prev=0
 for i in range(len(a)): prev=d[i]=max(a[i],prev)+b[i]
 return d
# batch releases vs individual releases: downstream waiting
for k in [1,5,10]:
 d=queue(arr,s*.5); release=np.repeat([d[min(i+k-1,len(d)-1)] for i in range(0,len(d),k)],k)[:len(d)]; end=queue(release,t); add(12,f'Mean total delay batch {k}',np.mean(end-arr),'Illustrative tandem queue; faster first stage; batch release policy; not observed tasks')
# 18: graph diffusion, same seeds and edge random draws per probability
G=nx.from_pandas_edgelist(q('select * from relationship'),'person_a','person_b'); edges=np.array([(p.index.get_loc(a),p.index.get_loc(b)) for a,b in G.edges]); seeds=r.choice(len(p),10,replace=False); u=r.random(len(edges))
for prob in [.03,.1,.2]:
 H=nx.Graph(); H.add_nodes_from(range(len(p))); H.add_edges_from(edges[u<prob]); reached=set().union(*(nx.node_connected_component(H,int(i)) for i in seeds)); add(18,f'Reach fraction transmission {prob}',len(reached)/len(p),'Single bond-percolation draw; hypothetical transmission; no timing or observed offers')
# 30: complementary skills Cobb-Douglas, equal increment
S=z('select * from skill').pivot(index='person_id',columns='skill',values='baseline').to_numpy(); S=np.maximum(S,.01); gains=[]
for j in range(S.shape[1]):
 a=S.copy(); a[:,j]=np.minimum(1,a[:,j]+.05); gains.append(np.exp(np.log(a).mean(1))-np.exp(np.log(S).mean(1)))
add(30,'Weakest skill maximizes marginal gain',np.mean(np.argmax(gains,axis=0)==S.argmin(1)),'Equal exponent geometric production function makes result structural; not empirical')
# 31: acquisition and retention under two hypothetical learning schedules
for rate,forget in [(.12,.06),(.06,.02)]:
 x=p.learning.to_numpy().copy()
 for _ in range(12): x+=rate*(1-x)
 add(31,f'Capability after training rate {rate}',x.mean(),'12 sessions; assumed acquisition and decay')
 for _ in range(12): x*=1-forget
 add(31,f'Capability after retention rate {rate}',x.mean(),'12 periods without practice; assumed decay')
# 34: comparative advantage with two skill proxies, pair random people
# Same seeded permutation as the first release. Drop self-matches before counting.
pair = r.permutation(len(S))
keep = pair != np.arange(len(S))
skills = S[:,:2] + .1
A, B = skills[keep], skills[pair[keep]]
first = (A>B).all(axis=1)
second = (B>A).all(axis=1)
ratio_a, ratio_b = A[:,0]/A[:,1], B[:,0]/B[:,1]
scope = f'{len(A)} ordered matches excluding self-pairs. Analysis and care proxies only.'
add(34,'Share with either person strictly ahead at both tasks',(first|second).mean(),scope)
add(34,'Share with unequal relative productivity ratios',
    (~np.isclose(ratio_a,ratio_b,rtol=1e-12,atol=1e-12)).mean(),
    scope+' A difference in ratios does not measure gains from trade.')
# 44: search costs and choice sets from offers
O=z('select * from opportunity order by person_id,offer'); V=(O.value-O.cost).to_numpy().reshape(len(p),12)
for k in [1,3,6,12]: add(44,f'Mean best net offer less search cost {k}',(V[:,:k].max(1)-.5*k).mean(),'All first k offers visible; hypothetical 0.5 cost per inspection; no behavioral overload')
# 48: direct sharing with network neighbors, diminishing recipient returns
base=p.resources.to_numpy(); donor=np.where(base>.7)[0]; received=np.zeros(len(p));
for i in donor:
 neighbors=[p.index.get_loc(a) for a in G.neighbors(p.index[i])]; received[neighbors]+=.05/len(neighbors)
add(48,'Net modeled utility change from transfers',np.sum(np.sqrt(base+received-.05*np.isin(np.arange(len(p)),donor))-np.sqrt(base)),'Resource transfer with square-root utility; no observed giving; fixed network')
pd.DataFrame(rows).to_csv(out/'results.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
