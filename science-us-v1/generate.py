"""US adult synthetic population v1.1. Usage: python generate.py [--n 10000] [--seed 2025] [--out .]
Calibration constants are solved once on a 200,000-person draw (params.json) and then frozen, so cohorts differ by sampling only."""
import argparse,json,sqlite3
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import norm
from targets import *
P=Path(__file__).parent; clip=lambda x,a=0.,b=1.:np.clip(x,a,b)
class Cal:
    def __init__(s,d=None): s.d=d or {}; s.fit=d is None
    def get(s,k,f):
        if s.fit: s.d[k]=np.asarray(f(),float).tolist()
        return np.asarray(s.d[k])
def additive(z,groups,targets,it=80):
    """Solve P(z>-sum(shift))=target for each margin by coordinate updates. z ~ latent; returns shifts per margin."""
    b=[np.zeros(len(t)) for t in targets]
    for _ in range(it):
        for g,(ix,t) in enumerate(zip(groups,targets)):
            tot=sum(b[k][groups[k]] for k in range(len(b)))
            for j,tj in enumerate(t):
                m=ix==j
                if m.any() and np.isfinite(tj): b[g][j]+=-np.quantile((z+tot)[m],1-tj)
    return np.concatenate(b)
def split(v,ts):
    o=[];i=0
    for t in ts:o.append(v[i:i+len(t)]);i+=len(t)
    return o
def people(n,seed,cal):
    r=np.random.default_rng(seed); reg=np.array([v for v in REGION.values()],float); reg[3,3]=BLS65-reg[:3,3].sum()
    # 1 region x broad age, refined to bands
    c=r.choice(16,n,p=(reg/reg.sum()).ravel()); region=c//4; br=c%4; t4564=reg[:,2].sum(); p5564=BLS5564/t4564; p75=BLS75/BLS65
    u=r.random(n); band=np.select([br==0,br==1,br==2],[0,np.where(u<.5,1,2),np.where(u<1-p5564,3,4)],np.where(u<1-p75,5,6))
    lo=np.array(EDGES)[band]; hi=np.array(EDGES)[band+1]; age=lo+np.floor(r.random(n)*(hi-lo)).astype(int)
    m=band==6; age[m]=75+np.minimum(np.floor(r.exponential(6.5,m.sum())),15).astype(int)
    female=r.random(n)<np.array([.49,.495,.50,.505,.515,.53,.57])[band]
    # 2 education and employment | age
    grp=np.array([0,1,1,1,2,3,3])[band]; keys=['16-24','25-54','55-64','65+']; E=np.array([EDU_POP[k] for k in keys],float)
    E[0,0]-=39766-reg[:,0].sum()/1000; E/=E.sum(1)[:,None]; edu=(r.random(n)[:,None]>np.cumsum(E,1)[grp]).sum(1).clip(0,4)
    # degrees need time: ages 18-21 swap bachelor's or higher with ages 22-24, keeping the 18-24 total
    yo=np.flatnonzero((age<22)&(edu>=3)); ol=r.permutation(np.flatnonzero((age>=22)&(age<25)&(edu<3)))[:len(yo)]; yo=yo[:len(ol)]; edu[yo],edu[ol]=edu[ol],edu[yo]
    ep=np.array([EP[k] for k in keys])[grp,edu]; ep65=(.184-p75*EP75)/(1-p75); ep=np.where(band==5,ep*ep65/.184,np.where(band==6,ep*EP75/.184,ep)); emp=r.random(n)<ep
    # 3 personal income: latent rank -> published age-specific quantile function
    eps=r.normal(size=n); ib=np.searchsorted([25,30,35,40,45,50,55,60,65,70,75],age,side='right'); young=age<62
    qz=norm.ppf([.25,.5,.75,.9,.95,.99]); tab=np.log(np.array(list(INC.values())))
    def income(b):
        lat=b[edu]+b[5]*female+np.where(emp,0,np.where(young,-1.3,-.5))+eps
        g=cal.get('rank',lambda:[np.quantile(lat[ib==k],np.linspace(0,1,401)) for k in range(12)])
        out=np.empty(n)
        for k in range(12):
            m=ib==k; z=norm.ppf(clip(np.interp(lat[m],g[k],np.linspace(0,1,401)),.0005,.9995)); y=np.interp(z,qz,tab[k])
            y=np.where(z<qz[0],tab[k][0]+(z-qz[0])*(tab[k][1]-tab[k][0])/(qz[1]-qz[0]),y); y=np.where(z>qz[-1],tab[k][-1]+(z-qz[-1])*(tab[k][-1]-tab[k][-2])/(qz[-1]-qz[-2]),y); out[m]=np.exp(y)
        return clip(out,1200,3e6)
    def fit():
        b=np.array([-.4,0,.1,.5,.8,-.3]); w=emp&(age>=25)&(age<65)
        for _ in range(30):
            y=income(b); med=np.array([np.median(y[w&(edu==k)]) for k in range(5)]); b[:5]+=.6*(np.log(EARN)-np.log(med/med[1])); b[5]+=.6*(np.log(SEXRATIO)-np.log(np.median(y[w&female])/np.median(y[w&~female])))
        return b
    inc=income(cal.get('income_coef',fit))
    # 4 partners (matched inside the cohort) and children
    pr=np.array([.13,.555,.66,.67,.66,.65,.48])[band]; part=r.random(n)<pr; partner=np.full(n,-1); key=age+r.normal(0,2.5,n)+np.where(female,2,0)
    M=np.flatnonzero(part&~female);F=np.flatnonzero(part&female); k=min(len(M),len(F)); M=r.permutation(M)[:k];F=r.permutation(F)[:k]; M=M[np.argsort(key[M])];F=F[np.argsort(key[F])]
    # couples: a calibrated share is matched inside the same education level, the rest on age alone
    um=r.random(k); uf=r.random(k)
    def match(q):
        a,b=[],[]; restm,restf=[M[um>=q]],[F[uf>=q]]
        for lv_ in range(5):
            m_=M[(um<q)&(edu[M]==lv_)]; f_=F[(uf<q)&(edu[F]==lv_)]; c_=min(len(m_),len(f_)); im=np.sort(np.random.default_rng(lv_).permutation(len(m_))[:c_]); jf=np.sort(np.random.default_rng(lv_+9).permutation(len(f_))[:c_]); a.append(m_[im]); b.append(f_[jf]); restm.append(np.delete(m_,im)); restf.append(np.delete(f_,jf))
        rm=np.concatenate(restm); rf=np.concatenate(restf); rm=rm[np.argsort(key[rm])]; rf=rf[np.argsort(key[rf])]; return np.concatenate(a+[rm]),np.concatenate(b+[rf])
    def fitq():
        qs=np.linspace(.2,.8,31); return [qs[np.argmin([abs((edu[match(q)[0]]==edu[match(q)[1]]).mean()-HOMOGAMY) for q in qs])]]
    M,F=match(cal.get('homogamy',fitq)[0]); partner[M]=F;partner[F]=M
    ku=np.array([.12,.28,.36,.07,.02,.01,.005])[band]; ko=np.array([.05,.15,.42,.40,.09,.03,.01])[band]; v=r.random(n); kid=np.where(v<ku,2,np.where(v<ku+ko,1,0)); hp=partner>=0
    kid[M]=np.where(r.random(k)<.5,kid[M],kid[F]); kid[F]=kid[M]
    # adults living in a relative's or shared household: rates by age are assumptions, NOT tuned to household income
    hid=np.where(hp,np.minimum(np.arange(n),np.maximum(partner,0)),np.arange(n)); wants=(~hp)&(r.random(n)<np.array([PARENTAL[0]/.87,PARENTAL[1]/.445,.10,.08,.07,.07,.12])[band])
    head=np.flatnonzero((~wants)&(hid==np.arange(n))); ho=head[np.argsort(age[head])]; ha=age[ho]
    for i in np.flatnonzero(wants):
        gap=r.uniform(20,38) if age[i]<45 else -r.uniform(18,35) if age[i]>=65 else r.uniform(-12,25); q=np.searchsorted(ha,age[i]+gap)+r.integers(-15,16); q=int(np.clip(q,0,len(ho)-1)); hid[i]=ho[q]
    region=region[hid]
    fam=inc+np.where(hp,inc[partner],0); hinc=np.bincount(hid,weights=inc,minlength=n)[hid]; adults=np.bincount(hid,minlength=n)[hid]; nk=np.where(kid>0,1+(r.random(n)<.55),0); hk=np.zeros(n,int); np.maximum.at(hk,hid,nk); size=adults+hk[hid]; poor=hinc<15650+5500*(size-1)
    # 5 health: P(fair/poor) by age x poverty (NHIS); index<0.4 defines fair/poor
    # plus gradients by education (25+) and employment, all solved together
    a3=np.digitize(age,[45,65]); za=r.normal(size=n); cell6=a3+3*poor; e6=np.where(age>=25,edu,5); em=emp.astype(int)
    def tg():
        non=[(FP_AGE[j]-FP_POOR[j]*poor[a3==j].mean())/(1-poor[a3==j].mean()) for j in range(3)]; base=np.array(FP_AGE)[a3]; w=age>=25; raw=np.array(FP_EDU)[edu]; ke=base[w].mean()/raw[w].mean(); te=[x*ke for x in FP_EDU]; t1=FP_EMP*base.mean()/.119; t0=(base.mean()-t1*emp.mean())/(1-emp.mean())
        return non+list(FP_POOR)+te+[np.nan]+[t0,t1]
    tt=cal.get('fp_targets',tg); T3=[tt[:6],tt[6:12],tt[12:]]; g3=[cell6,e6,em]
    s3=split(cal.get('fp_shift',lambda:additive(za,g3,T3)),T3); zf=za+s3[0][cell6]+s3[1][e6]+s3[2][em]; health=clip(.4-.18*zf,.02,1); fp=zf>0; health=np.where(fp,np.minimum(health,.3999),health)
    # 6 emergency savings: P(>=3 months expenses) by age and family income (SHED)
    ai=np.digitize(age,[30,45,60]); fi=np.digitize(fam,[25e3,50e3,100e3]); zs=r.normal(size=n)
    tab2=split(cal.get('saving',lambda:additive(zs,[fi,ai],[SAV_INC,SAV_AGE])),[SAV_INC,SAV_AGE]); z=zs+tab2[0][fi]+tab2[1][ai]
    exp_m=inc/12*.9
    low=cal.get('saving_low',lambda:_low(z,exp_m)); months_e=np.where(z>=0,3*np.exp(.95*z),3*np.exp(low[0]*z-low[1]*z*z)); savings=months_e*exp_m; savings=np.where(savings<1,0,savings); savings_months=clip(savings/(inc/12),0,72)
    # 7 loneliness and support: index<0.2 lonely; >=0.5 usually/always supported
    l4=np.digitize(age,[30,45,65]); zl=r.normal(size=n); f1=fp.astype(int); h1=hp.astype(int)
    def tl_(): p1=hp.mean(); k_=LONELY/(p1*LONELY_PART[1]+(1-p1)*LONELY_PART[0]); return [LONELY_PART[0]*k_,LONELY_PART[1]*k_]
    lp=cal.get('lonely_partner',tl_); g=[l4,f1,h1]; tl=[1-np.array(LONELY_AGE),1-np.array([LONELY_OK,LONELY_FP]),1-lp]
    s=split(cal.get('lonely',lambda:additive(zl,g,tl)),tl); zl=zl+s[0][l4]+s[1][f1]+s[2][h1]; cut=cal.get('support_cut',lambda:[np.quantile(zl,1-SUPPORTED)])[0]
    support=np.where(zl<0,.2*np.exp(.8*zl),np.where(zl<cut,.2+.3*zl/cut,.5+.5*(1-np.exp(-.8*(zl-cut)))))
    # 8 digital: index>=0.5 means ever uses AI chatbots (Pew, by age); education slope is an assumption
    d4=np.digitize(age,[30,50,65]); zd=.35*(edu-2)+r.normal(size=n); q=cal.get('ai',lambda:[np.quantile(zd[d4==j],1-AI_AGE[j]) for j in range(4)]); digital=norm.cdf((zd-q[d4])*.75)
    # 9 time use: ATUS age means, work by age x sex, compensation when working more/less
    T=np.array([A[b] for b in BANDS]); men=np.array([MENWORK[b] for b in BANDS]); wom=2*T[:,6]-men; target=np.where(female,wom[band],men[band])
    raw=np.where(emp,clip(r.normal(1,.25,n),.3,1.7),0); cell=band*2+female; sc=cal.get('work',lambda:[(target*1.)[cell==j].mean()/raw[cell==j].mean() for j in range(14)]); work=np.minimum(raw*sc[cell],11)
    student=r.random(n)<np.array([.45,.07,.03,.01,.01,.01,0])[band]
    cc=np.where(kid==2,CHILDCARE['u6'],np.where(kid==1,CHILDCARE['6-17'],0))*np.where(female,CHILDCARE_SEX['F'],CHILDCARE_SEX['M'])*r.gamma(4,.25,n)
    adult=(r.random(n)<.15)*r.gamma(2,.5,n)
    groom=cal.get('groom',lambda:[T[band,0].mean()-SLEEP])[0]
    mean={'sleep':T[:,0]-groom,'care':T[:,4]+T[:,5],'learn':T[:,7]+READING,'social':SOCIALIZING+T[:,8]+T[:,10],'leisure':T[:,9]-SOCIALIZING-READING}
    shape={'sleep':clip(r.normal(1,.09,n),.65,1.35),'care':cc+adult+.03,'learn':student*r.gamma(4,.25,n)*4+r.gamma(1.5,.2,n),'social':r.gamma(3,1/3,n)*(.6+.8*support),'leisure':r.gamma(9,1/9,n)}
    beta={'sleep':.22,'care':.04,'learn':.02,'social':.06,'leisure':.48}; H={}; dev=work-T[band,6]
    for kx in mean:
        f=cal.get('time_'+kx,lambda:[mean[kx][b]/shape[kx][band==b].mean() for b in range(7)]); H[kx]=np.maximum(shape[kx]*f[band]-beta[kx]*dev,.02 if kx!='sleep' else 4)
    H['sleep']=clip(H['sleep'],5,13); H['care']=np.minimum(H['care'],9); H['learn']=np.minimum(H['learn'],9)
    disc=[k_ for k_ in H if k_!='sleep']; room=24-work-H['sleep']-1.25; f=np.minimum(1,room/sum(H[k_] for k_ in disc))
    for k_ in disc: H[k_]=H[k_]*f
    other=24-work-sum(H.values())
    # 10 proxies WITHOUT direct US evidence (see evidence_register.csv, status=Assumed)
    pct=lambda x:pd.Series(x).rank(pct=True).to_numpy(); N=lambda sd:r.normal(0,sd,n); lf=np.log(fam)
    learning=clip(.30+.09*edu+N(.13)); autonomy=clip(.60+.04*(lf-11.2)+.15*(health-.6)+N(.16)); purpose=clip(.55+.25*(support-.6)+.1*(health-.6)+N(.16)); privacy=r.beta(2,2,n); access=clip(.30+.45*digital+.03*(edu-2)+N(.12)); lang=clip(np.where(r.random(n)<.08,r.uniform(.5,1,n),r.beta(1.2,12,n)))
    W=r.dirichlet(np.full(7,2.),n); lv=np.digitize(clip(pct(lf+N(1.0)),0,.9999),np.cumsum(LEFTOVER[::-1])/sum(LEFTOVER)); lv=np.minimum(lv,4)
    order=['never','rarely','sometimes','often','always']; ratio=np.array([1.02,1.0,.97,.92,.85])[lv]
    vary=r.random(n)<np.array(VARY)[fi]; community=region*20+r.integers(0,20,n)[hid]
    pid=np.array([f'US11-{seed}-{i+1:06d}' for i in range(n)])
    d=pd.DataFrame(dict(person_id=pid,age=age,resources=pct(fam),learning=learning,digital=digital,health=health,support=support,autonomy=autonomy,purpose=purpose,care=clip(H['care']/6),income=inc,savings_months=savings_months,privacy=privacy,language_barrier=lang,access=access,
      hours_sleep=H['sleep'],hours_work=work,hours_care=H['care'],hours_learn=H['learn'],hours_social=H['social'],hours_leisure=H['leisure'],hours_other=other))
    for j,k_ in enumerate('meaning money wellbeing connection growth freedom contribution'.split()): d['weight_'+k_]=W[:,j]
    d['community']=community; d['sex']=np.where(female,'F','M'); d['region']=np.array(list(REGION))[region]; d['education']=np.array(EDU)[edu]; d['employed']=emp.astype(int); d['student']=student.astype(int); d['partner_id']=np.where(hp,pid[partner],''); d['household_id']=pid[hid]; d['children']=np.array(['none','6-17','under 6'])[kid]; d['household_size']=size; d['family_income']=fam; d['household_income']=hinc; d['below_poverty_line']=poor.astype(int); d['fair_poor_health']=fp.astype(int); d['three_month_savings']=(z>=0).astype(int); d['liquid_savings']=savings; d['lonely']=(zl<0).astype(int); d['uses_ai_chatbot']=(digital>=.5).astype(int); d['income_varies']=vary.astype(int); d['money_left_over']=np.array(order)[lv]; d['spend_ratio']=ratio
    return d,r
def _low(z,e):
    best=None; m=z<0; Nn=len(z)
    for a in np.linspace(.2,3,29):
        for b in np.linspace(0,3,31):
            s=3*np.exp(a*z[m]-b*z[m]**2)*e[m]; f=abs((s<100).sum()/Nn-SAV_U100)+abs((s<500).sum()/Nn-SAV_U500)
            if best is None or f<best[0]: best=(f,a,b)
    return best[1:]
def network(d,r,deg=15):
    """Household ties plus ties that favour similar age and education. Tie rules are assumptions."""
    n=len(d); age=d.age.to_numpy(); edu=d.education.map({k:i for i,k in enumerate(EDU)}).to_numpy(); com=d.community.to_numpy(); ix=dict(zip(d.person_id,range(n))); S={}
    for i,p in enumerate(d.partner_id):
        if p and ix[p]>i: S[(i,ix[p])]=2
    for _,g in d.groupby('household_id').indices.items():
        for x in range(len(g)):
            for y in range(x+1,len(g)): S[(min(g[x],g[y]),max(g[x],g[y]))]=2
    want=n*deg//2; by=[np.flatnonzero(com==c) for c in range(80)]; regof=d.region.to_numpy(); byr={k:np.flatnonzero(regof==k) for k in REGION}
    while len(S)<want:
        i=r.integers(0,n,4*n); br=r.random(4*n)<.25; j=np.array([by[com[x]][int(u*len(by[com[x]]))] if not b else byr[regof[x]][int(u*len(byr[regof[x]]))] for x,u,b in zip(i,r.random(4*n),br)])
        ok=(i!=j)&(r.random(4*n)<np.exp(-np.abs(age[i]-age[j])/12-.45*np.abs(edu[i]-edu[j])))
        for x,y in zip(i[ok],j[ok]):
            S.setdefault((min(x,y),max(x,y)),int(com[x]!=com[y]))
            if len(S)>=want: break
    k=np.array(list(S)); t=np.array(list(S.values())); pid=d.person_id.to_numpy()
    return pd.DataFrame(dict(person_a=pid[k[:,0]],person_b=pid[k[:,1]],bridge=((com[k[:,0]]!=com[k[:,1]])).astype(int),tie=np.where(t==2,'household','social')))
SK=['analysis','communication','digital','practical','creative','planning','care','learning']
PROF={'analyst':{'analysis':.8,'digital':.7,'communication':.5},'caregiver':{'care':.8,'communication':.7,'practical':.6},'designer':{'creative':.8,'digital':.6,'communication':.5},'coordinator':{'planning':.8,'communication':.7,'digital':.5}}
def database(d,e,r,path):
    path.unlink(missing_ok=True); db=sqlite3.connect(path); db.execute('pragma foreign_keys=on'); n=len(d); ids=d.person_id.to_numpy()
    db.executescript('''CREATE TABLE person(person_id TEXT PRIMARY KEY NOT NULL, age INTEGER CHECK(age BETWEEN 18 AND 90) NOT NULL, resources REAL NOT NULL, learning REAL CHECK(learning BETWEEN 0 AND 1) NOT NULL, digital REAL CHECK(digital BETWEEN 0 AND 1) NOT NULL, health REAL CHECK(health BETWEEN 0 AND 1) NOT NULL, support REAL CHECK(support BETWEEN 0 AND 1) NOT NULL, autonomy REAL CHECK(autonomy BETWEEN 0 AND 1) NOT NULL, purpose REAL CHECK(purpose BETWEEN 0 AND 1) NOT NULL, care REAL NOT NULL, income REAL CHECK(income>0) NOT NULL, savings_months REAL CHECK(savings_months>=0) NOT NULL, privacy REAL NOT NULL, language_barrier REAL NOT NULL, access REAL CHECK(access BETWEEN 0 AND 1) NOT NULL, hours_sleep REAL NOT NULL, hours_work REAL NOT NULL, hours_care REAL NOT NULL, hours_learn REAL NOT NULL, hours_social REAL NOT NULL, hours_leisure REAL NOT NULL, hours_other REAL NOT NULL, weight_meaning REAL NOT NULL, weight_money REAL NOT NULL, weight_wellbeing REAL NOT NULL, weight_connection REAL NOT NULL, weight_growth REAL NOT NULL, weight_freedom REAL NOT NULL, weight_contribution REAL NOT NULL, community INTEGER NOT NULL, sex TEXT NOT NULL CHECK(sex IN ('F','M')), region TEXT NOT NULL CHECK(region IN ('Northeast','Midwest','South','West')), education TEXT NOT NULL CHECK(education IN ('Less than HS','HS graduate','Some college/associate','Bachelor','Advanced')), employed INTEGER NOT NULL CHECK(employed IN (0,1)), student INTEGER NOT NULL CHECK(student IN (0,1)), partner_id TEXT REFERENCES person, household_id TEXT REFERENCES person NOT NULL, children TEXT NOT NULL CHECK(children IN ('none','6-17','under 6')), household_size INTEGER NOT NULL, family_income REAL NOT NULL, household_income REAL NOT NULL, below_poverty_line INTEGER NOT NULL CHECK(below_poverty_line IN (0,1)), fair_poor_health INTEGER NOT NULL CHECK(fair_poor_health IN (0,1)), three_month_savings INTEGER NOT NULL CHECK(three_month_savings IN (0,1)), liquid_savings REAL NOT NULL, lonely INTEGER NOT NULL CHECK(lonely IN (0,1)), uses_ai_chatbot INTEGER NOT NULL CHECK(uses_ai_chatbot IN (0,1)), income_varies INTEGER NOT NULL CHECK(income_varies IN (0,1)), money_left_over TEXT NOT NULL CHECK(money_left_over IN ('never','rarely','sometimes','often','always')), spend_ratio REAL NOT NULL,
      CHECK(hours_sleep>=5 AND hours_other>=1 AND hours_work>=0 AND hours_leisure>=0), CHECK(abs(hours_sleep+hours_work+hours_care+hours_learn+hours_social+hours_leisure+hours_other-24)<1e-6), CHECK(abs(weight_meaning+weight_money+weight_wellbeing+weight_connection+weight_growth+weight_freedom+weight_contribution-1)<1e-6));
    CREATE TABLE relationship(person_a TEXT REFERENCES person NOT NULL, person_b TEXT REFERENCES person NOT NULL, bridge INTEGER, tie TEXT, PRIMARY KEY(person_a,person_b), CHECK(person_a<>person_b));
    CREATE TABLE decision(person_id TEXT REFERENCES person NOT NULL, month INTEGER CHECK(month BETWEEN 1 AND 120), prior REAL CHECK(prior BETWEEN 0 AND 1), evidence REAL, forecast REAL CHECK(forecast BETWEEN 0 AND 1), outcome INTEGER CHECK(outcome IN (0,1)), reward REAL, loss REAL CHECK(loss>=0), PRIMARY KEY(person_id,month));
    CREATE TABLE opportunity(person_id TEXT REFERENCES person NOT NULL, offer INTEGER, month INTEGER CHECK(month BETWEEN 1 AND 120), value REAL, expiry INTEGER CHECK(expiry BETWEEN month AND 120), cost REAL CHECK(cost>=0), PRIMARY KEY(person_id,offer));
    CREATE TABLE skill(person_id TEXT REFERENCES person NOT NULL, skill TEXT, baseline REAL CHECK(baseline BETWEEN 0 AND 1), PRIMARY KEY(person_id,skill));
    CREATE TABLE occupation(occupation TEXT, skill TEXT, requirement REAL CHECK(requirement BETWEEN 0 AND 1), PRIMARY KEY(occupation,skill));
    CREATE TABLE task(person_id TEXT REFERENCES person NOT NULL, activity TEXT, mode INTEGER CHECK(mode BETWEEN 0 AND 3), duration REAL CHECK(duration>=0), setup REAL, verification REAL, fee REAL CHECK(fee>=0), privacy_cost REAL CHECK(privacy_cost>=0), PRIMARY KEY(person_id,activity,mode));
    CREATE TABLE life_event(person_id TEXT REFERENCES person NOT NULL, month INTEGER CHECK(month BETWEEN 1 AND 120), kind TEXT, severity REAL CHECK(severity BETWEEN 0 AND 1), PRIMARY KEY(person_id,month,kind));
    CREATE TABLE personal_value(person_id TEXT REFERENCES person NOT NULL, dimension TEXT, weight REAL, baseline REAL, PRIMARY KEY(person_id,dimension));''')
    put=lambda t,x:db.executemany(f"insert into {t} values({','.join('?'*x.shape[1])})",x.astype(object).to_numpy().tolist())
    db.execute('pragma foreign_keys=off'); put('person',d.assign(partner_id=d.partner_id.replace('',None))); db.commit(); db.execute('pragma foreign_keys=on'); put('relationship',e); dg=d.digital.to_numpy(); ln=d.learning.to_numpy(); inc=d.income.to_numpy()
    # decisions: outcomes depend on traits, and the forecast is the calibrated posterior given the visible signal
    mo=np.arange(10,121,10); K=len(mo); mu=2.2*(ln-ln.mean())+1.2*(d.health.to_numpy()-.65)+.8*(d.support.to_numpy()-.6); mu=np.repeat(mu,K); x=mu+r.normal(0,.8,n*K); sig=x+r.normal(0,.9,n*K); v=.8**2*.9**2/(.8**2+.9**2); post=(mu*.9**2+sig*.8**2)/(.8**2+.9**2); inv=lambda a:1/(1+np.exp(-a)); prob=inv(x)
    put('decision',pd.DataFrame(dict(a=np.repeat(ids,K),b=np.tile(mo,n),c=inv(mu/np.sqrt(1+np.pi*.64/8)),d=sig,e=inv(post/np.sqrt(1+np.pi*v/8)),f=(r.random(n*K)<prob).astype(int),g=r.lognormal(3,.6,n*K),h=r.lognormal(3.2,.8,n*K))))
    m=np.sort(r.integers(1,121,(n,12)),1).ravel(); put('opportunity',pd.DataFrame(dict(a=np.repeat(ids,12),b=np.tile(np.arange(1,13),n),c=m,d=r.lognormal(3,.7,n*12)*np.exp(.6*(np.repeat(ln,12)-ln.mean())),e=np.minimum(m+r.integers(1,7,n*12),120),f=r.uniform(0,20,n*12))))
    sk=np.column_stack([clip((dg if s=='digital' else ln)+r.normal(0,.13,n)) for s in SK]); put('skill',pd.DataFrame(dict(a=np.repeat(ids,8),b=np.tile(SK,n),c=sk.ravel())))
    put('occupation',pd.DataFrame([(o,s,q.get(s,.3)) for o,q in PROF.items() for s in SK]))
    f=[]; 
    for act in ['work','learn','social','care']:
        h=d['hours_'+act].to_numpy()
        for k in range(4): f.append(pd.DataFrame(dict(a=ids,b=act,c=k,d=h*(1-[0,.15,.3,.25][k]*dg),e=[0,.05,.2,.3][k],f=[0,.03,.08,.12][k],g=inc/12*[0,.003,.008,.012][k],h=d.privacy.to_numpy()*[0,.1,.3,.5][k])))
    put('task',pd.concat(f)); ev={}; emp=d.employed.to_numpy(); yr=LAYOFF/emp.mean(); hz=1-(1-yr)**(1/12)
    for i in np.flatnonzero(emp):
        if d.age.iat[i]>=67: continue
        t=1
        for t0 in np.flatnonzero(r.random(120)<hz)+1:
            if t0<t: continue
            L=min(1+r.geometric(1/3.),12); t=t0+L
            for q in range(t0,min(t,121)): ev[(ids[i],int(q),'layoff')]=.6
    pv=np.where(d.income_varies==1,.08,0)
    for i in np.flatnonzero(pv):
        for q in np.flatnonzero(r.random(120)<pv[i])+1: ev[(ids[i],int(q),'low_income_month')]=float(r.beta(2,6))
    db.executemany('insert into life_event values(?,?,?,?)',[(*k,v) for k,v in ev.items()])
    base=np.column_stack([d.purpose,clip(np.log1p(d.savings_months)/3),d.health,d.support,d.learning,d.autonomy,clip(d.hours_social/4)]); D='meaning money wellbeing connection growth freedom contribution'.split()
    put('personal_value',pd.DataFrame(dict(a=np.repeat(ids,7),b=np.tile(D,n),c=d[['weight_'+x for x in D]].to_numpy().ravel(),d=base.ravel()))); db.commit()
    for q_ in ['person(household_id)','person(partner_id)','person(community)','relationship(person_b)','life_event(kind)']: db.execute(f"create index ix_{q_.replace('(','_').replace(')','')} on {q_}")
    db.commit(); T=[x[0] for x in db.execute("select name from sqlite_master where type='table'")]; c={'counts':{t:db.execute(f'select count(*) from {t}').fetchone()[0] for t in T},'integrity':db.execute('pragma integrity_check').fetchone()[0],'foreign_key_violations':len(db.execute('pragma foreign_key_check').fetchall())}; db.close(); return c
def params():
    f=P/'params.json'
    if f.exists(): return Cal(json.loads(f.read_text()))
    c=Cal(); 
    # rank tables depend on the income coefficients, so refit them last
    people(200000,1,c); f.write_text(json.dumps(c.d)); return Cal(json.loads(f.read_text()))
def build(n,seed,out,csv=True):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); d,r=people(n,seed,params()); e=network(d,r)
    d=d.copy()
    if csv: d.to_csv(out/'people.csv',index=False); e.to_csv(out/'relationships.csv',index=False)
    c=database(d,e,r,out/'us_population.sqlite'); (out/'build_checks.json').write_text(json.dumps(c,indent=2)); return d,e,c
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--n',type=int,default=10000); a.add_argument('--seed',type=int,default=2025); a.add_argument('--out',default=str(P)); a=a.parse_args(); print(json.dumps(build(a.n,a.seed,a.out)[2],indent=1))
