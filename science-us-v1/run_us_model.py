"""Run the repository's integrated model on a US cohort. Usage: python run_us_model.py [repo_root] [n_replicates]
Also writes objective_tests.csv (framework hypotheses H1-H4) and drivers.csv (each input shuffled between people, first 5 cohorts).
Changes to the model text are limited to the replacements below. Versions:
 A data only + retirement applied once, to people working and under 67 at baseline; simultaneous events no longer overwrite each other
 C, D stress tests on B: fees tripled; AI time savings halved
 B A + spending from the US 'money left over' distribution instead of the original 85-97% of income"""
import sys,json,tempfile,subprocess; from pathlib import Path
import numpy as np,pandas as pd
from generate import build
P=Path(__file__).resolve().parent; ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P.parent; K=int(sys.argv[2]) if len(sys.argv)>2 else 20
SRC=(ROOT/'science-integrated/run.py').read_text(); MASK='((age>=67)&(p.age.values<67)&(p.employed.values==1))'
FIX=[('np.where(age>=67,.65,1)',f'np.where({MASK},.65,1)'),('np.where(age>=67,.5,1)',f'np.where({MASK},.5,1)'),('shock[row[1]-1,ix[row[0]]]=row[2]','shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])'),('for seed in [2034,2035,2036]','for seed in [2034]')]
SPEND=[('inc*(.85+.12*p.care.values)','inc*p.spend_ratio.values')]
EFF=[('for eff in [.7,1,1.3]','for eff in [1]')]
def run(d,fix):
    s=SRC
    for a,b in fix+EFF: assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    o=d/'science-integrated'; o.mkdir(exist_ok=True); (o/'run.py').write_text(s); q=subprocess.run([sys.executable,str(o/'run.py')],capture_output=True,text=True); assert q.returncode==0,q.stderr[-2000:]
    e=pd.read_csv(o/'endpoints.csv').pivot(index='person_id',columns='policy',values='utility')*100; a=pd.read_csv(o/'annual.csv'); c=pd.read_csv(o/'checks.csv'); assert c.time_error.max()<1e-9 and c.privacy_violations.sum()==0; return e,a
rows=[];sub=[];an=[];ht=[];dr=[]
TIME=[f'hours_{x}' for x in 'sleep work care learn social leisure other'.split()]
DRV={'time use and employment (calibrated averages)':TIME+['employed'],'digital skill (calibrated)':['digital'],'savings (calibrated)':['savings_months'],'income (calibrated)':['income'],'health (calibrated)':['health'],'support (calibrated)':['support'],'spending rule (partly calibrated)':['spend_ratio'],'priority weights (assumed)':['W'],'AI access (assumed)':['access'],'learning (assumed)':['learning'],'purpose (assumed)':['purpose'],'autonomy (assumed)':['autonomy'],'privacy (assumed)':['privacy']}
for k in range(K):
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/'science-v4').mkdir(); (t/'science-v5').mkdir(); d,e,_=build(1000,3000+k,t/'science-v4'); (t/'science-v4/us_population.sqlite').rename(t/'science-v5/extensions.sqlite')
        for name,f in [('A data + retirement once',FIX),('B A + US spending',FIX+SPEND),('C B + fees tripled',FIX+SPEND+[('fees=T.fee.values.reshape(n,4,4)','fees=3*T.fee.values.reshape(n,4,4)')]),('D B + AI time savings halved',FIX+SPEND+[('np.array([0,.15,.3,.25])*eff','np.array([0,.15,.3,.25])*.5*eff')])]:
            u,a=run(t,f); g=u.sub(u['Human-led'],axis=0)
            rows.append(dict(version=name,cohort=3000+k,human=u['Human-led'].mean(),best=u.mean().idxmax(),share_adaptive_ahead=(g.Adaptive>0).mean(),**{x:g[x].mean() for x in ['AI-Enabled','AI-First','AI-Native','Adaptive']}))
            j=g.Adaptive.reindex(d.person_id).to_numpy(); fi=np.digitize(d.family_income,[5e4,1e5])
            for lab,ix,nm in [('age',np.digitize(d.age,[30,45,65]),['18-29','30-44','45-64','65+']),('family income',fi,['<50k','50-100k','100k+']),('employed',d.employed,['no','yes'])]:
                for i,z in enumerate(nm): sub.append(dict(version=name,cohort=3000+k,group=lab,level=z,gain=j[np.asarray(ix)==i].mean()))
            if name.startswith('B'):
                q=d.set_index('person_id').loc[u.index]; W=q[[c for c in q if c.startswith('weight_')]].to_numpy(); b=np.column_stack([q.purpose,np.clip(np.log1p(q.savings_months)/3,0,1),q.health,q.support,q.learning,q.autonomy,np.clip(q.hours_social/4,0,1)]); best=u.idxmax(axis=1)
                ht.append(dict(cohort=3000+k,H1_sd_points_same_outcomes_different_priorities=(W@b.mean(0)*100).std(),H2_share_weakest_is_not_best_gain=(((W*np.minimum(.1,1-b)).argmax(1))!=b.argmin(1)).mean(),**{'H3_share_best_'+x:(best==x).mean() for x in ['Human-led','AI-Enabled','AI-First','AI-Native','Adaptive']},H4_native_mean_gain=g['AI-Native'].mean(),H4_native_share_ahead=(g['AI-Native']>0).mean(),H4_adaptive_mean_gain=g.Adaptive.mean(),H4_adaptive_share_ahead=(g.Adaptive>0).mean()))
                if k<5:
                    base=g[['AI-Enabled','AI-First','AI-Native','Adaptive']]; csvp=t/'science-v4/people.csv'; keep=csvp.read_bytes(); import sqlite3
                    for lab,cs in DRV.items():
                        x=d.copy(); cs=[c for c in d if c.startswith('weight_')] if cs==['W'] else cs; o=np.random.default_rng(99+k).permutation(len(d)); x[cs]=d[cs].to_numpy()[o]; x=x.astype({c:d[c].dtype for c in cs}); x.to_csv(csvp,index=False)
                        # task records depend on time use, digital, income and privacy, so rebuild them
                        db=t/'science-v5/extensions.sqlite'; kb=db.read_bytes(); c_=sqlite3.connect(db); M={'work':'hours_work','learn':'hours_learn','social':'hours_social','care':'hours_care'}
                        for act,hc in M.items():
                            for mo,(sv,fe,pr) in enumerate(zip([0,.15,.3,.25],[0,.003,.008,.012],[0,.1,.3,.5])): c_.executemany('update task set duration=?,fee=?,privacy_cost=? where person_id=? and activity=? and mode=?',[(float(h*(1-sv*dg)),float(ic/12*fe),float(pv*pr),pid,act,mo) for h,dg,ic,pv,pid in zip(x[hc],x.digital,x.income,x.privacy,x.person_id)])
                        if lab.startswith(('learning','digital')): # the model reads these through the skill table
                            sk=pd.read_sql('select * from skill',c_).pivot(index='person_id',columns='skill',values='baseline').loc[d.person_id]; use=[z_ for z_ in sk if (z_=='digital')==lab.startswith('digital')]; sk[use]=sk[use].to_numpy()[o]
                            c_.executemany('update skill set baseline=? where person_id=? and skill=?',[(float(v),i_,z_) for z_ in use for i_,v in sk[z_].items()])
                        c_.commit(); c_.close(); uu,_a=run(t,f); gg=uu.sub(uu['Human-led'],axis=0)[base.columns]; dr.append(dict(cohort=3000+k,input=lab,mean_change_in_personal_gain=float(np.abs(gg.Adaptive-base.Adaptive).mean()),adaptive_gain_after=float(gg.Adaptive.mean()),adaptive_gain_before=float(base.Adaptive.mean()),ai_first_after=float(gg['AI-First'].mean()),ai_first_before=float(base['AI-First'].mean()))); db.write_bytes(kb)
                    csvp.write_bytes(keep)
            a['version']=name; an.append(a[a.year.isin([1,10])])
r=pd.DataFrame(rows); r.to_csv(P/'model_replicates.csv',index=False); s=pd.DataFrame(sub).groupby(['version','group','level'],sort=False).gain.agg(['mean','min','max']); s.to_csv(P/'model_subgroups.csv')
H=pd.DataFrame(ht).set_index('cohort').agg(['mean','min','max']).T; H.to_csv(P/'objective_tests.csv'); print(H.round(3).to_string()); D=pd.DataFrame(dr).groupby('input').mean(numeric_only=True).drop(columns='cohort').sort_values('mean_change_in_personal_gain',ascending=False); D.to_csv(P/'drivers.csv'); print(D.round(3).to_string())
z=r.groupby('version')[['human','AI-Enabled','AI-First','AI-Native','Adaptive','share_adaptive_ahead']].agg(['mean','min','max']); z.to_csv(P/'model_summary.csv'); print(z.T.round(3).to_string()); print(r.groupby('version').best.value_counts()); print(s.round(2).to_string()); q=pd.concat(an); print(q[q.policy.isin(['Human-led','Adaptive'])].groupby(['version','policy','year']).mean(numeric_only=True).drop(columns=['seed','efficiency']).round(3).T.to_string())
