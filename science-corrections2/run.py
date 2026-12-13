from pathlib import Path
import numpy as np,pandas as pd,sqlite3
P=Path(__file__).resolve().parent; R=P.parent
p=pd.read_csv(R/'science-v4/people.csv'); n=len(p); rng=np.random.default_rng(2033); rows=[]
def add(w,case,v,unit): rows.append(dict(week=w,case=case,value=float(v),unit=unit))
clip=lambda x:np.clip(x,0,1)
with sqlite3.connect(R/'science-v4/life.sqlite') as c:
 h=pd.read_sql_query('select * from history where month=120',c)
 a=pd.read_sql_query('select * from annual_activity where month=120',c)
with sqlite3.connect(R/'science-v5/extensions.sqlite') as c:
 t=pd.read_sql_query('select * from task',c); s=pd.read_sql_query('select * from skill',c).pivot(index='person_id',columns='skill',values='baseline'); v=pd.read_sql_query('select * from personal_value',c)
# 19 distinct loneliness proxy: desired minus meaningful contact, with mediation quality sensitivity
need=clip(.35+.4*p.weight_connection.to_numpy()+rng.normal(0,.12,n)); base=p.support.to_numpy()
for quality in [-.3,0,.3]:
 contact=clip(base+.15); meaningful=clip(base+quality*.5); loneliness=np.maximum(need-meaningful,0); initial=np.maximum(need-base,0)
 add(19,f'mediation quality {quality}: increased contact and loneliness',np.mean((contact>base)&(loneliness>initial+1e-9))*100,'percent')
# 20 held-out dyad compatibility proxy, compare nearest profile vs random, no empirical labels
x=p[['learning','digital','health','support','autonomy','purpose']].to_numpy(); dist=((x[:,None]-x[None,:])**2).mean(2); np.fill_diagonal(dist,np.inf); near=dist.argmin(1); random=(np.arange(n)+rng.integers(1,n,n))%n
for mix in [0,.5,1]:
 def score(j): return mix*(1-np.sqrt(dist[np.arange(n),j]))+(1-mix)*(1-np.abs(x[:,0]+x[j,0]-1))
 add(20,f'similarity weight {mix}: nearest minus random compatibility',np.mean(score(near)-score(random))*100,'points')
# 26 separate time and cognitive effort; compare matched task modes
b=t[t['mode']==0].set_index(['person_id','activity']); z=t[t['mode']==2].set_index(['person_id','activity']).join(b[['duration']],rsuffix='_human'); saved=z.duration_human-z.duration-z.setup/20-z.verification
for burden in [.25,1,3]:
 effort=z.duration_human-z.duration-burden*(z.verification+z.setup/20); add(26,f'verification effort multiplier {burden}: time saved but effort increased',np.mean((saved>0)&(effort<0))*100,'percent tasks')
# 29 outage loss distinct from capability gap: scenario-specific assumed fallback
q=a.pivot(index=['person_id','activity'],columns='mode',values='independent'); assist=a.pivot(index=['person_id','activity'],columns='mode',values='assisted');
for fallback in [0,.5,1]:
 outage=q[3]*fallback; add(29,f'fallback fraction {fallback}: native outage output below human',np.mean(outage<q[0])*100,'percent tasks')
# 35 explicit illustrative occupation profiles, no empirical validation
profiles={'analyst':{'analysis':.8,'digital':.7,'communication':.5},'caregiver':{'care':.8,'communication':.7,'practical':.6},'designer':{'creative':.8,'digital':.6,'communication':.5},'coordinator':{'planning':.8,'communication':.7,'digital':.5}}
req=pd.DataFrame(profiles).T.reindex(columns=s.columns).fillna(.3); req.to_csv(P/'occupation_profiles.csv')
for threshold in [.05,.1,.2]:
 gap=np.maximum(req.to_numpy()[None,:,:]-s.to_numpy()[:,None,:],0).mean(2); add(35,f'mean shortfall <= {threshold}: at least one profile',np.mean(gap.min(1)<=threshold)*100,'percent people')
# 45 explicit choice between human and AI-first, privacy tradeoff sensitivity
privacy=p.set_index('person_id').privacy.reindex(z.index.get_level_values(0)).to_numpy();
for price in [0,.5,2]:
 net=saved.to_numpy()-price*privacy*.3; add(45,f'privacy time-equivalent multiplier {price}: choose AI-first',np.mean(net>0)*100,'percent tasks')
# 46 satisfaction separate stochastic response, not observed; achievement = unweighted outcomes
B=v.pivot(index='person_id',columns='dimension',values='baseline'); W=v.pivot(index='person_id',columns='dimension',values='weight'); achievement=B.mean(1); utility=(B*W).sum(1); noise=rng.normal(0,.12,n); top=achievement>=achievement.quantile(.75)
for mix in [0,.5,1]:
 satisfaction=clip(mix*utility+(1-mix)*B['meaning']+noise); add(46,f'utility weight {mix}: top achievers below median satisfaction',np.mean(satisfaction[top]<np.median(satisfaction))*100,'percent top achievers')
# 11 timing correction: equal dose, assess mean over final week and 14 days after end
for decay in [.001,.01,.03]:
 for name,schedule in [('daily',np.full(28,5)),('weekly',np.tile([0,0,0,0,0,0,35],4))]:
  skill=p.learning.to_numpy().copy(); hist=[]
  for minutes in np.r_[schedule,np.zeros(14)]:
   skill=(skill+(1-skill)*(1-np.exp(-.003*minutes)))*(1-decay); hist.append(skill.mean()*100)
  add(11,f'{name} decay {decay}: final training week mean',np.mean(hist[21:28]),'points'); add(11,f'{name} decay {decay}: day 42',hist[-1],'points')
d=pd.DataFrame(rows); assert np.isfinite(d.value).all(); d.to_csv(P/'results.csv',index=False); print(d.to_string(index=False))
