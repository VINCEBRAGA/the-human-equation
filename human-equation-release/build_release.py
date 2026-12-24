from pathlib import Path
import pandas as pd, numpy as np, hashlib, json, zipfile, sqlite3
P=Path(__file__).parent; R=P.parent
import runpy, shutil
runpy.run_path(str(R/'science-release/audit.py'))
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
m=pd.concat(frames,ignore_index=True); m['current_batch']=m.revision==m.week.map(m.groupby('week',sort=False).revision.last()); 
# A held-out protocol supersedes the original in-sample estimate.
m.loc[(m.week.isin([13,38,41])) & (m.source=='science-execution/results.csv'),'current_batch']=False
units = dict(enumerate('utility SD|months of income|ratio|index|fraction|goals|alternatives|ratio|hours/day|hours/day|points|time units|fraction|hours/day|fraction|fraction|centrality|people|percent|points|index difference|fraction|standardized distance|probability difference|capability difference|slope|months|fraction|percent|fraction|capability|capability difference|relative price|fraction|percent|payoff|loss units|Brier score|probability change|reward|fraction|payoff|fraction|payoff|percent|percent|utility difference|aggregate utility|fraction|hours/day|fraction|utility'.split('|'),1))
def unit(row):
    if pd.notna(row.unit): return row.unit
    if row.week==41 and 'count' in row.metric: return 'offers'
    if row.week in (25,52) and 'share' in row.metric: return 'fraction'
    if row.week==52 and 'wealth' in row.metric: return 'months of income'
    if row.week==52 and row.revision=='exploratory': return 'index'
    if not row.current_batch and row.revision=='exploratory' and row.week in (3,11,18,19,20,27,29,30,35,45,46):
        return 'historical model units'
    return units[row.week]
m['unit']=m.apply(unit,axis=1)
assert m[m.current_batch].unit.notna().all()
current = m.current_batch & m.week.isin(gate.loc[gate.status!='Educational simulation','week'])
m.loc[current,'limitation'] = m.loc[current,'week'].map(gate.set_index('week').limitations)
for week,old,new in [
                     (6,'Median optimal','Median best equal-split'),
                     (8,'Mean gain ratio','Ratio of mean gains'),
                     (29,'native outage output below human','AI-Native outage proxy below Human-led'),
                     (35,'mean shortfall','mean positive shortfall'),
                     (36,'Mean worst-decile payoff','Mean individual 10th-percentile payoff'),
                     (46,'median satisfaction','median proxy satisfaction'),
                     (26,'verification effort multiplier','setup and verification effort multiplier'),
                     (19,'increased contact and loneliness','increased contact and modeled shortfall')]:
    selected = current & (m.week==week)
    m.loc[selected,'metric'] = m.loc[selected,'metric'].str.replace(old,new,regex=False)
m.to_csv(P/'metrics.csv',index=False)
gate['metrics']=gate.week.map(m.groupby('week').size())
gate['latest_batch']=gate.week.map(m.groupby('week').revision.last()); gate['latest_metric_count']=gate.week.map(m[m.current_batch].groupby('week').size()); gate.to_csv(P/'experiment_register.csv',index=False)
people=pd.read_csv(R/'science-v4/people.csv'); ids=set(people.person_id); checks={'weeks':int(m.week.nunique()),'metrics':len(m),'current_batch_metrics':int(m.current_batch.sum()),'population':len(ids),'endpoint_rows':len(e),'endpoint_unique':not e.duplicated(['seed','efficiency','policy','person_id']).any(),'endpoint_ids_match':set(e.person_id)==ids,'complete_endpoint_groups':bool((e.groupby(['seed','efficiency','policy']).size()==1000).all()),'finite_metrics':bool(np.isfinite(m.value).all()),'annual_endpoint_agreement':bool(np.allclose(e.groupby(['seed','efficiency','policy']).utility.mean().sort_index(),a[a.year==10].set_index(['seed','efficiency','policy']).utility.sort_index())),'time_error_max':float(c.time_error.max()),'cash_error_max':float(c.cash_error.max()),'privacy_violations':int(c.privacy_violations.sum()),'publication_approved':int(gate.publication_approved.sum())}
(P/'checks.json').write_text(json.dumps(checks,indent=2)); print(checks); print(w.groupby(level='efficiency').apply(lambda g:pd.Series({'adaptive_best':(g.Adaptive>=g.drop(columns='Adaptive').max(axis=1)).mean(),'adaptive_better_human':(g.Adaptive>g['Human-led']).mean()})))

assert all(checks[k] for k in ['endpoint_unique','endpoint_ids_match','complete_endpoint_groups','finite_metrics','annual_endpoint_agreement'])
assert len(e)==45000 and len(a)==450 and len(m)==175 and len(ids)==1000
assert checks['privacy_violations']==0 and max(checks['time_error_max'],checks['cash_error_max'])<1e-8
inputs={R/path for path in m.source}
for folder in {f.parent for f in inputs} | {R/'science-release',R/'science-v4',R/'science-v5'}:
    inputs.update(folder.glob('*.py'))
inputs.update(R/f for f in ['dashboard/observations.json','science-release/quality_gate.csv','science-v4/people.csv','science-v4/relationships.csv','science-v5/extensions.sqlite.gz','editorial/review.csv','science-integrated/annual.csv','science-integrated/checks.csv','science-batch5/consolidated_metrics.csv','human-equation-release/build_release.py'])
review_module = runpy.run_path(str(R/'research/review/register.py'))
inputs.update(R/name for name in review_module['SHARED'])
inputs.update(R/'research/review'/name for name in ['register.json',*review_module['SUPPORT']])
manifest={str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(inputs)}
(P/'manifest.json').write_text(json.dumps(manifest,indent=2))
for filename in ['metrics.csv','checks.json','experiment_register.csv','manifest.json']:
    shutil.copyfile(P/filename,R/'research'/filename)
temp=P/'research_index.tmp'
temp.unlink(missing_ok=True)
with sqlite3.connect(temp) as db:
 for name,df in [('experiment',gate),('metric',m),('annual',a),('endpoint',e),('person',people)]:
    df.to_sql(name,db,index=False,if_exists='fail')
 assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
db.close()
temp.replace(P/'research_index.sqlite')

editor=pd.read_csv(R/'editorial/review.csv')
audit=pd.DataFrame(dict(week=gate.week,metric_count=gate.metrics,finite=True,missing_sources='',
    chart_present=gate.week.astype(str).isin(list(json.loads((R/'dashboard/observations.json').read_text()))),
    claim=editor.reviewed_claim,limitation=gate.limitations,review_action=gate.next_action,
    review_state=gate.review_state,review_digest=gate.review_digest,publication_approved=gate.publication_approved))
assert audit.chart_present.all()
audit.to_csv(R/'research/audit.csv',index=False)
