from pathlib import Path
import pandas as pd, numpy as np, hashlib, json, zipfile, sqlite3
P=Path(__file__).parent; R=P.parent
base=pd.read_csv(R/'science-batch5/consolidated_metrics.csv'); gate=pd.read_csv(R/'science-release/quality_gate.csv'); base['revision']='exploratory'; frames=[base]
for folder in ['science-corrections','science-corrections2']:
 d=pd.read_csv(R/folder/'results.csv').rename(columns={'case':'metric'}); d['source']=folder+'/results.csv'; d['revision']=folder; d['limitation']=d.week.map(gate.set_index('week').limitations); frames.append(d)
a=pd.read_csv(R/'science-integrated/annual.csv'); e=pd.read_csv(R/'science-integrated/endpoints.csv'); c=pd.read_csv(R/'science-integrated/checks.csv'); w=e.pivot(index=['seed','efficiency','person_id'],columns='policy',values='utility'); rows=[]
for eff,g in w.groupby(level='efficiency'):
 for policy in g.columns:
  rows.append([52,f'efficiency {eff}: {policy} mean endpoint utility',g[policy].mean(),'Hypothetical dynamics; local heuristic; fixed policies allow fallback'])
 rows.append([52,f'efficiency {eff}: adaptive strictly beats human share',(g.Adaptive>g['Human-led']).mean(),'Conditional on simulated population and assumptions'])
 rows.append([52,f'efficiency {eff}: adaptive matches or beats all share',(g.Adaptive>=g.drop(columns='Adaptive').max(axis=1)).mean(),'Includes ties; conditional simulation'])
d=pd.DataFrame(rows,columns=['week','metric','value','limitation']); d['source']='science-integrated/endpoints.csv'; d['revision']='integrated'; frames.append(d)
m=pd.concat(frames,ignore_index=True); m['current_batch']=m.revision==m.week.map(m.groupby('week',sort=False).revision.last()); m.to_csv(P/'metrics.csv',index=False)
gate['latest_batch']=gate.week.map(m.groupby('week').revision.last()); gate['latest_metric_count']=gate.week.map(m[m.current_batch].groupby('week').size()); gate['publication_approved']=False; gate.to_csv(P/'experiment_register.csv',index=False)
people=pd.read_csv(R/'science-v4/people.csv'); ids=set(people.person_id); checks={'weeks':int(m.week.nunique()),'metrics':len(m),'current_batch_metrics':int(m.current_batch.sum()),'population':len(ids),'endpoint_rows':len(e),'endpoint_unique':not e.duplicated(['seed','efficiency','policy','person_id']).any(),'endpoint_ids_match':set(e.person_id)==ids,'complete_endpoint_groups':bool((e.groupby(['seed','efficiency','policy']).size()==1000).all()),'finite_metrics':bool(np.isfinite(m.value).all()),'annual_endpoint_agreement':bool(np.allclose(e.groupby(['seed','efficiency','policy']).utility.mean().sort_index(),a[a.year==10].set_index(['seed','efficiency','policy']).utility.sort_index())),'time_error_max':float(c.time_error.max()),'cash_error_max':float(c.cash_error.max()),'privacy_violations':int(c.privacy_violations.sum()),'publication_approved':0}
(P/'checks.json').write_text(json.dumps(checks,indent=2)); print(checks); print(w.groupby(level='efficiency').apply(lambda g:pd.Series({'adaptive_best':(g.Adaptive>=g.drop(columns='Adaptive').max(axis=1)).mean(),'adaptive_better_human':(g.Adaptive>g['Human-led']).mean()})))
folders=['science-v4','science-v5','science-execution','science-validation','science-batch3','science-batch4','science-batch5','science-release','science-corrections','science-corrections2','science-integrated']; files=[f for folder in folders for f in (R/folder).iterdir() if f.is_file() and f.suffix!='.zip']; manifest={str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}; (P/'manifest.json').write_text(json.dumps(manifest,indent=2));
with sqlite3.connect(P/'research_index.sqlite') as db:
 for name,df in [('experiment',gate),('metric',m),('annual',a),('endpoint',e),('person',people)]: df.to_sql(name,db,index=False,if_exists='replace')
 print(db.execute('pragma integrity_check').fetchone())
