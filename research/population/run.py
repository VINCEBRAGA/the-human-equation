from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent; R=P.parents[1]
p=pd.read_csv(R/'science-v4/people.csv').set_index('person_id')
e=pd.read_csv(R/'science-integrated/endpoints.csv').query('efficiency == 1').pivot(index=['seed','person_id'],columns='policy',values='utility')
assert len(p)==1000 and len(e)==3000 and not e.isna().any().any()
weights={'Reference':pd.Series(1.,index=p.index)}
for col in ['age','resources','digital','access','weight_growth']:
 for side in ['lower','upper']:
  q=p[col].rank(pct=True,method='average'); weights[f'{col}: {side}']=1+3*((q<=.25) if side=='lower' else (q>.75)).astype(float)
weights['Combined disadvantage']=1+3*((p.resources<=p.resources.median()) & (p.digital<=p.digital.median()) & (p.access<=p.access.median())).astype(float)
rows=[]
for name,w in weights.items():
 a=w.reindex(e.index.get_level_values('person_id')).to_numpy(); assert np.isfinite(a).all()
 for policy in e:
  d=e[policy]-e['Human-led']; rows.append([name,policy,np.average(e[policy],weights=a),np.average(d,weights=a),np.average(d>0,weights=a),np.average(e[policy]>=e.max(axis=1)-1e-12,weights=a),w.sum()**2/(w**2).sum()])
r=pd.DataFrame(rows,columns=['scenario','policy','mean_utility','delta_vs_human','share_above_human','share_joint_best','effective_person_count']); r.to_csv(P/'results.csv',index=False)
print(r[r.policy=='Adaptive'].to_string(index=False)); print(r.loc[r.groupby('scenario').mean_utility.idxmax(),['scenario','policy']].to_string(index=False))
