from pathlib import Path
import pandas as pd,numpy as np,json
P=Path(__file__).resolve().parent; R=P.parents[1]
p=pd.read_csv(R/'science-v4/people.csv'); e=pd.read_csv(R/'science-v4/relationships.csv'); x=pd.read_csv(R/'science-integrated/endpoints.csv'); c=pd.read_csv(R/'science-integrated/checks.csv'); w=x.pivot(index=['seed','efficiency','person_id'],columns='policy',values='utility'); d=w.Adaptive-w['Human-led']; rows=[]
for (seed,eff),v in d.groupby(level=['seed','efficiency']):
 rows.append(dict(seed=seed,efficiency=eff,mean_gain=v.mean(),median_gain=v.median(),p10=v.quantile(.1),p90=v.quantile(.9),share_positive=(v>0).mean(),mean_loss=v[v<0].mean(),mean_positive=v[v>0].mean()))
pd.DataFrame(rows).to_csv(P/'seed_results.csv',index=False)
checks=dict(unique_people=bool(p.person_id.is_unique),time_error=float((p.filter(regex='^hours_').sum(axis=1)-24).abs().max()),weight_error=float((p.filter(regex='^weight_').sum(axis=1)-1).abs().max()),orphan_edges=int((~e.person_a.isin(p.person_id)|~e.person_b.isin(p.person_id)).sum()),self_edges=int((e.person_a==e.person_b).sum()),endpoint_rows=len(x),endpoint_unique=bool(~x.duplicated(['seed','efficiency','person_id','policy']).any()),endpoint_bounded=bool(x.utility.between(0,1).all()),max_time_error=float(c.time_error.max()),max_cash_error=float(c.cash_error.max()),privacy_violations=int(c.privacy_violations.sum()))
(P/'checks.json').write_text(json.dumps(checks,indent=2)); print(checks); print(pd.DataFrame(rows).to_string(index=False))
