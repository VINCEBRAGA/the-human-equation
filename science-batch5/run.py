import numpy as np,pandas as pd,sqlite3
from pathlib import Path
from sklearn.linear_model import QuantileRegressor, LinearRegression
P=Path(__file__).parent; root=P.parent; r=np.random.default_rng(2031)
c=sqlite3.connect(root/'science-v4/life.sqlite'); e=sqlite3.connect(root/'science-v5/extensions.sqlite'); q=lambda s:pd.read_sql_query(s,c); z=lambda s:pd.read_sql_query(s,e)
p=q('select * from person order by person_id').set_index('person_id'); n=len(p); rows=[]
def add(w,m,v,l): rows.append(dict(week=w,metric=m,value=float(v),limitation=l))
clip=lambda x:np.clip(x,0,1)
# 02 repeated stochastic savings paths, same people
inc=p.income.values/12; start=inc*p.savings_months.values; cash=np.broadcast_to(start,(200,n)).copy()
for t in range(120): cash+=inc*(.1-.7*(r.random(cash.shape)<.025))
add(2,'Median individual P90-P10 final net wealth in monthly income units',np.median((np.quantile(cash,.9,axis=0)-np.quantile(cash,.1,axis=0))/inc),'200 paths; fixed income and expense; simplified financial model')
# 03 nonlinear synthetic utility, marginal money gain by health
m=p.savings_months.values; h=p.health.values; u=lambda m,h:h*(1-np.exp(-m/4)); gain=u(m+1,h)-u(m,h)
for label,mask in [('low health',h<=np.quantile(h,.25)),('high health',h>=np.quantile(h,.75))]: add(3,label+' mean marginal money utility',gain[mask].mean(),'Assumed multiplicative saturating utility; not fitted satisfaction')
# 14 outage matched conditional exposure, annual activity
x=q('select h.person_id,h.mode,h.month,h.outage,a.active,a.available,a.released from history h join annual_activity a using(person_id,mode,month) where h.mode>0'); a=x[x.active==1];
for k in [0,1]: add(14,f'Mean released hours active outage={k}',a[a.outage==k].released.mean(),'Annual snapshots; outage imposed by generator; no recovery duration')
# 15 grid allocation of one discretionary hour
f=np.linspace(0,1,101); output=p.learning.values[:,None]*np.sqrt(f); rest=p.health.values[:,None]*np.sqrt(1-f); utility=p.weight_growth.values[:,None]*output+p.weight_wellbeing.values[:,None]*rest; add(15,'Median productive fraction under weighted objective',np.median(f[utility.argmax(1)]),'Hypothetical two-use schedule; not actual productivity')
# 19 mediation intensity curve
v=np.linspace(0,1,101); conn=clip(p.support.values[:,None]+.3*v-.4*v*v); add(19,'Median maximizing mediation intensity',np.median(v[conn.argmax(1)]),'Assumed inverted U; connection proxy not loneliness')
# 21 factorial synergy under capacity constraint
A=.2*p.learning.values; B=.2*p.digital.values; base=p.support.values; both=clip(base+A+B+.5*A*B); add(21,'Mean factorial interaction',np.mean(both-clip(base+A)-clip(base+B)+base),'Assumed synergy and ceiling; not observed collaboration')
# 24 confidence vs correctness on held-out months
d=z('select * from decision'); d['confidence']=np.maximum(d.forecast,1-d.forecast); d['correct']=((d.forecast>=.5)==d.outcome).astype(int); g=d.groupby('person_id')[['confidence','correct']].mean(); add(24,'Mean confidence minus accuracy', (g.confidence-g.correct).mean(),'Generated forecasts; confidence proxy; not self-reported confidence')
# 26 quantile regression of task overhead by digital ability
T=z('select * from task where mode>0').join(p[['digital']],on='person_id'); T['overhead']=T.setup/20+T.verification; X=T[['digital']].to_numpy(); y=T.overhead.to_numpy();
for tau in [.1,.5,.9]: add(26,f'Overhead digital slope q={tau}',QuantileRegressor(quantile=tau,alpha=0,solver='highs').fit(X,y).coef_[0],'Overhead fixed by mode in generator; not fatigue; pooled task rows')
# 27 Markov adaptation
for k in [0,1]:
 prob=.08+.2*p.learning.values+.15*k; add(27,f'Expected months to adaptation prior experience={k}',np.mean(1/prob),'Two-state absorbing chain; assumed transition probabilities')
# 28 evolving weights
W=p.filter(like='weight_').to_numpy(); W2=W*np.array([1.2,.8,1.5,1.2,.6,1,1.1]); add(28,'Share changing highest priority',np.mean(W.argmax(1)!=W2.argmax(1)),'Hypothetical life-stage weight multipliers; no observed preference changes')
# 29 dual outcomes
h=q('select person_id,mode,month,connection from history where month=120'); a=q('select person_id,mode,avg(assisted-independent) gap from annual_activity where month=120 group by person_id,mode'); j=h.merge(a); b=j[j['mode']==0].set_index('person_id'); t=j[j['mode']==3].set_index('person_id'); add(29,'Share higher connection and positive assistance gap',np.mean((t.connection>b.connection)&(t.gap>0)),'Connection and assistance gap proxies; neither measures autonomy or dependency directly')
# 33 supply demand
S=z('select * from skill').pivot(index='person_id',columns='skill',values='baseline').to_numpy(); supply=(S>.6).sum(); supply2=(clip(S+.15)>.6).sum(); add(33,'Relative price after capability increase',supply/max(supply2,1),'Fixed demand and inverse supply price; illustrative equilibrium')
# 36 portfolio robustness
shocks=r.uniform(.1,1,(200,8)); spec=np.eye(8)[S.argmax(1)]; diversified=np.ones_like(S)/8; for_spec=(spec*S)@shocks.T; for_div=(diversified*S)@shocks.T; add(36,'Mean worst-decile payoff specialist',np.quantile(for_spec,.1,axis=1).mean(),'Fixed allocations and independent demand shocks'); add(36,'Mean worst-decile payoff diversified',np.quantile(for_div,.1,axis=1).mean(),'Same shocks; no training cost')
# 40 bandit learning
truth=np.stack([.3+.4*p.learning.values,.3+.4*p.digital.values],1); uniforms=r.random((120,n,2)); explore=r.random((120,n)); choices=r.integers(0,2,(120,n));
for eps in [0,.1,.3]:
 counts=np.ones((n,2)); sums=np.ones((n,2))*.5; rewards=[]
 for t in range(120):
  a=np.where(explore[t]<eps,choices[t],(sums/counts).argmax(1)); y=uniforms[t,np.arange(n),a]<truth[np.arange(n),a]; counts[np.arange(n),a]+=1; sums[np.arange(n),a]+=y; rewards.append(y.mean())
 add(40,f'Mean reward epsilon={eps}',np.mean(rewards),'Stationary two-arm bandit; synthetic probabilities; shared random draws')
# 46 weighted vs unweighted achievement
V=z('select * from personal_value'); B=V.pivot(index='person_id',columns='dimension',values='baseline').to_numpy(); W=V.pivot(index='person_id',columns='dimension',values='weight').to_numpy(); add(46,'Share top achievement quartile below median weighted utility',np.mean((B*W).sum(1)[B.mean(1)>=np.quantile(B.mean(1),.75)]<np.median((B*W).sum(1))),'Weighted utility proxy not reported satisfaction')
# 47 proxy optimization
baselines = V.pivot(index='person_id',columns='dimension',values='baseline')
weights = V.pivot(index='person_id',columns='dimension',values='weight')
gains = weights * (1-baselines).clip(upper=.1)
add(47,'Mean utility gain lost optimizing money proxy',
    (gains.max(axis=1)-gains['money']).mean(),
    'Same potential gain capped by headroom. Multiply by 100 for dashboard points.')
# 52 dynamic mixed policy, explicit new simplified microsimulation
T=z('select * from task'); dur=T.pivot(index='person_id',columns=['activity','mode'],values='duration').to_numpy().reshape(n,4,4); setup=T.pivot(index='person_id',columns=['activity','mode'],values='setup').to_numpy().reshape(n,4,4); ver=T.pivot(index='person_id',columns=['activity','mode'],values='verification').to_numpy().reshape(n,4,4); fee=T.pivot(index='person_id',columns=['activity','mode'],values='fee').to_numpy().reshape(n,4,4); shocks=r.random((120,n))<.025; outage=r.random((120,n))<.04; noise=r.normal(0,.01,(120,n)); trajectories=[]
for policy in ['human','adaptive']:
 cash=start.copy(); skill=p.learning.values.copy(); health=p.health.values.copy(); connection=p.support.values.copy();
 for t in range(120):
  saving=dur[:,:,0,None]-dur-setup/20-ver; score=saving-fee/inc[:,None,None]*10; score[:,:,1:]*=skill[:,None,None]; choice=score.argmax(2) if policy=='adaptive' else np.zeros((n,4),int); choice=np.where(outage[t,:,None],0,choice); choice=np.where(cash[:,None]>0,choice,0); idx=np.arange(n)[:,None]; act=np.arange(4)[None,:]; release=saving[idx,act,choice].sum(1); cost=fee[idx,act,choice].sum(1); cash+=inc*(.1-.7*shocks[t])-cost; skill=clip(skill+.015*(p.hours_learn.values+.35*release)*(1-skill)-.012*skill); health=clip(health+.01*(.7-health)+.002*release+noise[t]); connection=clip(connection+.02*(p.support.values-connection)+.002*release); 
  if (t+1)%12==0: trajectories.append(dict(policy=policy,year=(t+1)//12,skill=skill.mean(),health=health.mean(),connection=connection.mean(),net_wealth_months=np.mean(cash/inc)))
 for key,val in [('skill',skill.mean()),('health',health.mean()),('connection',connection.mean()),('net wealth months',np.mean(cash/inc))]: add(52,policy+' '+key,val,'New simplified dynamic model; fixed income, no network feedback, no V5 event integration; policy maximizes time minus fee proxy')
pd.DataFrame(trajectories).to_csv(P/'trajectories.csv',index=False); pd.DataFrame(rows).to_csv(P/'results.csv',index=False); print(pd.DataFrame(rows).to_string(index=False))
