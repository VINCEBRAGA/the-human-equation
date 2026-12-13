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
    for f in ['science-batch5/consolidated_metrics.csv','science-release/quality_gate.csv','science-release/audit.json','editorial/posts.md']:
        (t/f).unlink()
    for d in [folder,'research']:
        for f in ['metrics.csv','experiment_register.csv','checks.json','manifest.json']:
            (t/d/f).unlink()
    shutil.copyfile(root/'science-v5/extensions.sqlite.gz',t/'science-v5/extensions.sqlite.gz')
    for script in [folder+'/build_release.py','dashboard/build.py']:
        subprocess.run([sys.executable,str(t/script)],cwd=t,check=True)
    for f in ['editorial/posts.md','science-release/quality_gate.csv','science-release/audit.json']:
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
