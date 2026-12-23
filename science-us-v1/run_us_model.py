"""Run the repository's integrated model on a US cohort. Usage: python run_us_model.py [repo_root] [n_replicates]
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
rows=[];sub=[];an=[]
for k in range(K):
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/'science-v4').mkdir(); (t/'science-v5').mkdir(); d,e,_=build(1000,3000+k,t/'science-v4'); (t/'science-v4/us_population.sqlite').rename(t/'science-v5/extensions.sqlite')
        for name,f in [('A data + retirement once',FIX),('B A + US spending',FIX+SPEND),('C B + fees tripled',FIX+SPEND+[('fees=T.fee.values.reshape(n,4,4)','fees=3*T.fee.values.reshape(n,4,4)')]),('D B + AI time savings halved',FIX+SPEND+[('np.array([0,.15,.3,.25])*eff','np.array([0,.15,.3,.25])*.5*eff')])]:
            u,a=run(t,f); g=u.sub(u['Human-led'],axis=0)
            rows.append(dict(version=name,cohort=3000+k,human=u['Human-led'].mean(),best=u.mean().idxmax(),share_adaptive_ahead=(g.Adaptive>0).mean(),**{x:g[x].mean() for x in ['AI-Enabled','AI-First','AI-Native','Adaptive']}))
            j=g.Adaptive.reindex(d.person_id).to_numpy(); fi=np.digitize(d.family_income,[5e4,1e5])
            for lab,ix,nm in [('age',np.digitize(d.age,[30,45,65]),['18-29','30-44','45-64','65+']),('family income',fi,['<50k','50-100k','100k+']),('employed',d.employed,['no','yes'])]:
                for i,z in enumerate(nm): sub.append(dict(version=name,cohort=3000+k,group=lab,level=z,gain=j[np.asarray(ix)==i].mean()))
            a['version']=name; an.append(a[a.year.isin([1,10])])
r=pd.DataFrame(rows); r.to_csv(P/'model_replicates.csv',index=False); s=pd.DataFrame(sub).groupby(['version','group','level'],sort=False).gain.agg(['mean','min','max']); s.to_csv(P/'model_subgroups.csv')
z=r.groupby('version')[['human','AI-Enabled','AI-First','AI-Native','Adaptive','share_adaptive_ahead']].agg(['mean','min','max']); z.to_csv(P/'model_summary.csv'); print(z.T.round(3).to_string()); print(r.groupby('version').best.value_counts()); print(s.round(2).to_string()); q=pd.concat(an); print(q[q.policy.isin(['Human-led','Adaptive'])].groupby(['version','policy','year']).mean(numeric_only=True).drop(columns=['seed','efficiency']).round(3).T.to_string())
