"""Compare cohorts with published figures. role: target = used to calibrate; holdout = never used to calibrate."""
import sys,json; from pathlib import Path
import numpy as np,pandas as pd
from targets import *; from generate import people,network,params
def stats(d):
    o=[];a=d.age; add=lambda *x:o.append(x); m=lambda c,w=None:float(d.loc[slice(None) if w is None else w,c].mean())
    sh=lambda x:float(np.mean(x)); reg=np.array([v for v in REGION.values()],float); reg[3,3]=BLS65-reg[:3,3].sum(); br=np.digitize(a,[25,45,65])
    for j,k in enumerate(['18-24','25-44','45-64','65+']): add('target','Population share '+k,reg[:,j].sum()/reg.sum(),sh(br==j),'S1')
    for j,k in enumerate(REGION): add('target','Region share '+k,reg[j].sum()/reg.sum(),sh(d.region==k),'S1')
    for k,(l,h) in {'25-54':(25,54),'55-64':(55,64),'65+':(65,99)}.items():
        w=a.between(l,h); p=np.array(EDU_POP[k]); add('target',f"Bachelor's or higher {k}",p[3:].sum()/p.sum(),sh(d.education[w].isin(EDU[3:])),'S2')
        add('target',f'Employed {k}',{'25-54':.806,'55-64':.647,'65+':.184}[k],m('employed',w),'S2')
    for l,h,v in [(25,29,49870),(40,44,64500),(60,64,51060),(75,99,31640)]: add('target',f'Median personal income {l}{('-'+str(h)) if h<99 else '+'}',v,float(d.income[a.between(l,h)].median()),'S3')
    w=(d.employed==1)&a.between(25,64); y=d.income[w].groupby(d.education[w]).median(); hs=y['HS graduate']
    add('target','Median pay, less than HS / HS',EARN[0],y['Less than HS']/hs,'S4'); add('target','Median pay, advanced / HS',EARN[4],y['Advanced']/hs,'S4')
    for j,(l,h) in enumerate([(18,44),(45,64),(65,99)]): add('target',f'Fair or poor health {l}{('-'+str(h)) if h<99 else '+'}',FP_AGE[j],m('fair_poor_health',a.between(l,h)),'S9')
    for j,(l,h) in enumerate([(18,29),(30,44),(45,59),(60,99)]): add('target',f'3-month savings age {l}{('-'+str(h)) if h<99 else '+'}',SAV_AGE[j],m('three_month_savings',a.between(l,h)),'S7')
    fi=np.digitize(d.family_income,[25e3,50e3,100e3])
    for j,k in enumerate(['<25k','25-50k','50-100k','100k+']): add('target','3-month savings family income '+k,SAV_INC[j],m('three_month_savings',fi==j),'S7')
    add('target','Savings under $100',SAV_U100,sh(d.liquid_savings<100),'S7'); add('target','Lonely usually/always',LONELY,m('lonely'),'S10')
    for j,(l,h) in enumerate([(18,29),(30,49),(50,64),(65,99)]): add('target',f'Uses AI chatbots {l}{('-'+str(h)) if h<99 else '+'}',AI_AGE[j],m('uses_ai_chatbot',a.between(l,h)),'S12')
    bd=np.digitize(a,EDGES[1:-1])
    for j in [1,2,4,5]:
        t=A[BANDS[j]]; add('target','Work hours/day '+BANDS[j],t[6],m('hours_work',bd==j),'S6'); add('target','Care hours/day '+BANDS[j],t[4]+t[5],m('hours_care',bd==j),'S6'); add('target','Leisure excl. social/reading '+BANDS[j],t[9]-SOCIALIZING-READING,m('hours_leisure',bd==j),'S6')
    f=d.fair_poor_health; w=a>=25; r_=lambda x,y:float(x)/float(y)
    add('target',"Fair/poor health ratio, less than HS / bachelor's+",.252/.061,r_(f[w&(d.education=='Less than HS')].mean(),f[w&d.education.isin(EDU[3:])].mean()),'S18')
    add('target','Fair/poor health ratio, HS / bachelor\'s+',.167/.061,r_(f[w&(d.education=='HS graduate')].mean(),f[w&d.education.isin(EDU[3:])].mean()),'S18')
    pm=d.partner_id!=''; add('target','Loneliness ratio, unpartnered / partnered',.17/.06,r_(d.lonely[~pm].mean(),d.lonely[pm].mean()),'S20')
    ed=d.set_index('person_id').education; add('target','Couples with the same education',.547,sh(ed.loc[d.partner_id[pm]].to_numpy()==d.education[pm].to_numpy()),'S21')
    sf=d.household_id!=d.person_id; add('target','Living in another household 18-24',.58,sh((sf&~pm)[a.between(18,24)]),'S22'); add('target','Living in another household 25-34',.16,sh((sf&~pm)[a.between(25,34)]),'S22')
    # holdouts
    h1=d.drop_duplicates('household_id'); add('holdout','One-person households',.30,sh(h1.household_size==1),'S23')
    add('holdout','Loneliness ratio, family income under $30k / $100k+ (approximate bands)',.16/.06,r_(d.lonely[d.family_income<30e3].mean(),d.lonely[d.family_income>=100e3].mean()),'S20')
    hh=d.drop_duplicates('household_id').household_income
    add('holdout','Median household income',87460,float(hh.median()),'S13'); add('holdout','Mean personal income (published: ages 15+)',70390,m('income'),'S3'); add('holdout','Personal income $100k+ (published: ages 15+)',.179,sh(d.income>=1e5),'S14'); add('holdout','Personal income $200k+ (published: ages 15+)',.048,sh(d.income>=2e5),'S14')
    add('holdout','3-month savings, all adults',.55,m('three_month_savings'),'S7'); add('holdout','Savings of $5,000+',.38,sh(d.liquid_savings>=5000),'S7'); add('holdout','Fair or poor health, all adults',.136,m('fair_poor_health'),'S9'); add('holdout','Uses AI chatbots, all adults',.49,m('uses_ai_chatbot'),'S12'); add('holdout','Income varies, all adults',.30,m('income_varies'),'S8')
    add('holdout','Below poverty line (published: all ages, approximate)',.10,m('below_poverty_line'),'S17')
    add('holdout','Fair/poor health 65+ (2024)',.243,m('fair_poor_health',a>=65),'S15');
    add('holdout','Women average paid work hours/day (published: ages 15+)',2.84,m('hours_work',d.sex=='F'),'S6'); add('holdout',"Bachelor's or higher, women 25+ (2024)",.401,sh(d.education[(a>=25)&(d.sex=='F')].isin(EDU[3:])),'S16')
    return pd.DataFrame(o,columns=['role','statistic','published','synthetic','source'])
def integrity(d,e):
    h=[c for c in d if c.startswith('hours_')]; ix=d.set_index('person_id'); p=d[d.partner_id!='']
    return dict(missing=int(d.isna().sum().sum()),duplicate_ids=int(d.person_id.duplicated().sum()),max_day_error=float((d[h].sum(axis=1)-24).abs().max()),min_sleep=float(d.hours_sleep.min()),min_any_hours=float(d[h].min().min()),partners_reciprocal=bool((ix.loc[p.partner_id,'partner_id'].to_numpy()==p.person_id.to_numpy()).all()),self_ties=int((e.person_a==e.person_b).sum()),duplicate_ties=int(e.duplicated(['person_a','person_b']).sum()),
      tie_age_correlation=float(np.corrcoef(np.r_[ix.age[e.person_a],ix.age[e.person_b]],np.r_[ix.age[e.person_b],ix.age[e.person_a]])[0,1]),mixed_region_households=int((d.groupby('household_id').region.nunique()>1).sum()),mixed_community_households=int((d.groupby('household_id').community.nunique()>1).sum()),under22_with_degree=int(((d.age<22)&d.education.isin(EDU[3:])).sum()),isolated=int(len(d)-len(set(e.person_a)|set(e.person_b))))
if __name__=='__main__':
    P=Path(__file__).parent; d=pd.read_csv(P/'people.csv',keep_default_na=False); e=pd.read_csv(P/'relationships.csv'); v=stats(d); c=params(); reps=[stats(people(1000,3000+k,c)[0]).synthetic for k in range(20)]; R=np.array(reps); v['rep20_low']=R.min(0); v['rep20_high']=R.max(0); v['relative_error']=v.synthetic/v.published-1; v.round(4).to_csv(P/'validation.csv',index=False); i=integrity(d,e); (P/'integrity.json').write_text(json.dumps(i,indent=1)); print(v.round(3).to_string()); print(i)
