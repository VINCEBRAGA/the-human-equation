"""Test the complete derived-index build from CSVs without preexisting outputs."""
from pathlib import Path
import json, hashlib, shutil, sqlite3, tempfile, subprocess, sys
import pandas as pd

root=Path(__file__).resolve().parents[1]
folder='human-equation-release'
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    manifest=json.loads((root/folder/'manifest.json').read_text())
    for name,digest in manifest.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    for name in [folder,'dashboard','research','editorial','science-release',*[f.name for f in root.glob('science-*') if f.name!='science-release']]:
        shutil.copytree(root/name,t/name,ignore=shutil.ignore_patterns('*.sqlite','*.gz','index.html','__pycache__'))
    (t/'beta').mkdir()
    shutil.copyfile(root/'beta/app.js',t/'beta/app.js')
    for f in ['science-batch5/consolidated_metrics.csv','science-release/quality_gate.csv','science-release/audit.json','editorial/posts.md']:
        (t/f).unlink()
    for d in [folder,'research']:
        for f in ['metrics.csv','experiment_register.csv','checks.json','manifest.json']:
            (t/d/f).unlink()
    shutil.copyfile(root/'science-v5/extensions.sqlite.gz',t/'science-v5/extensions.sqlite.gz')
    for script in [folder+'/build_release.py','dashboard/build.py']:
        subprocess.run([sys.executable,str(t/script)],cwd=t,check=True)
    for f in ['editorial/posts.md','science-release/quality_gate.csv','science-release/audit.json','research/audit.csv','research/checks.json','research/manifest.json']:
        assert (t/f).read_bytes()==(root/f).read_bytes(),f
    for d in [folder,'research']:
        for name in ['metrics.csv','experiment_register.csv']:
            pd.testing.assert_frame_equal(pd.read_csv(t/d/name),pd.read_csv(root/d/name),rtol=1e-9,atol=1e-11)
    with sqlite3.connect(root/folder/'research_index.sqlite') as old, sqlite3.connect(t/folder/'research_index.sqlite') as new:
        for name in ['person','annual','endpoint','metric','experiment']:
            sql='select * from '+name
            pd.testing.assert_frame_equal(pd.read_sql(sql,old),pd.read_sql(sql,new),rtol=1e-9,atol=1e-11)
    def layout(path):
        html=path.read_text()
        head,tail=html.split('const D=',1)
        return head,tail.split('; const O=',1)[1]
    assert layout(t/'dashboard/index.html')==layout(root/'dashboard/index.html')
    assert (t/'dashboard/index.html').stat().st_size>1_000_000
print('Verified clean index build, five SQLite tables, editorial drafts and dashboard layout')

# Independently check four previously mismatched definitions against chart data.
import numpy as np
def verify_consistency():
    charts=json.loads((root/'dashboard/observations.json').read_text())
    m=pd.read_csv(root/'research/metrics.csv')
    def current(w):
        return m.loc[(m.week==w)&m.current_batch,'value'].to_numpy()
    def hist(w, values):
        counts,edges=np.histogram(values,bins=16)
        np.testing.assert_array_equal(counts,charts[str(w)]['counts'])
        np.testing.assert_allclose(edges,charts[str(w)]['edges'],atol=1e-10)
    people=pd.read_csv(root/'science-v4/people.csv')
    traits=people['age resources learning digital health support autonomy purpose care income savings_months privacy language_barrier access'.split()]
    dist=np.sqrt((((traits-traits.mean())/traits.std(ddof=0))**2).mean(axis=1))
    np.testing.assert_allclose(current(23),[dist.median()])
    np.testing.assert_allclose(pd.read_csv(root/'dashboard/distance23.csv').distance,dist)
    hist(23,dist)
    with sqlite3.connect((root/'science-v5/extensions.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        skills=pd.read_sql('select * from skill',db).pivot(index='person_id',columns='skill',values='baseline')
        values=pd.read_sql('select * from personal_value',db)
        tasks=pd.read_sql('select * from task',db)
    rng=np.random.default_rng(2030)
    for scale in (1,.8,.95):
        rng.exponential(scale,1000)
    rng.choice(1000,10,replace=False)
    rng.random(len(pd.read_csv(root/'science-v4/relationships.csv')))
    pairs=rng.permutation(1000)
    keep=pairs!=np.arange(1000)
    a=skills[['analysis','care']].clip(lower=.01).to_numpy()+.1
    left,right=a[keep],a[pairs[keep]]
    first=int((left>right).all(axis=1).sum())
    second=int((right>left).all(axis=1).sum())
    assert len(left)==999 and [first,second,len(left)-first-second]==charts['34']['values']
    ratios=lambda a:a[:,0]/a[:,1]
    np.testing.assert_allclose(current(34),[(first+second)/len(left),
        (~np.isclose(ratios(left),ratios(right),rtol=1e-12,atol=1e-12)).mean()])
    values['gain']=values.weight*(1-values.baseline).clip(upper=.1)
    wide=values.pivot(index='person_id',columns='dimension',values='gain')
    lost=wide.max(axis=1)-wide.money
    np.testing.assert_allclose(current(47),[lost.mean()])
    hist(47,lost*100)
    tasks['cost']=tasks.duration+tasks.setup/20+tasks.verification
    chosen=tasks.loc[tasks.groupby(['person_id','activity']).cost.idxmin()]
    modes=chosen.groupby('person_id')['mode'].nunique()
    assert modes.value_counts().reindex([1,2,3,4],fill_value=0).tolist()==charts['51']['values']
    np.testing.assert_allclose(current(51),[(modes>1).mean()])
verify_consistency()
print('Verified feature set, pair direction, money selection and task-mode counts.')
