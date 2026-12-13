from pathlib import Path
import tempfile, shutil, subprocess, sys, json
import pandas as pd
from pandas.testing import assert_frame_equal
root=Path(__file__).resolve().parents[1]
jobs={'science-execution':'run.py','science-validation':'validate.py','science-batch3':'run.py','science-batch4':'run.py','science-batch5':'run.py','science-corrections':'run.py','science-corrections2':'run.py','science-integrated':'run.py'}
report=[]
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 for d in ['science-v4','science-v5',*jobs]: shutil.copytree(root/d,t/d)
 for d,script in jobs.items():
  for old in (t/d).glob('*.csv'):
   old.unlink()
  r={'job':d,'files':[]}
  try:
   p=subprocess.run([sys.executable,str(t/d/script)],cwd=t,capture_output=True,text=True,timeout=600)
   r['returncode']=p.returncode
   if p.returncode: r['error']=p.stderr[-2000:]
   else:
    for f in sorted((root/d).glob('*.csv')):
     if f.name=='consolidated_metrics.csv': continue
     try:
      assert_frame_equal(pd.read_csv(f),pd.read_csv(t/d/f.name),check_exact=False,rtol=1e-9,atol=1e-11)
      r['files'].append({'file':f.name,'match':True})
     except Exception as e:r['files'].append({'file':f.name,'match':False,'error':str(e)[:500]})
  except Exception as e:r['error']=str(e)
  report.append(r); print(json.dumps(r),flush=True)

if len(report)!=8 or sum(len(r['files']) for r in report)!=14 or any(
    r.get('returncode')!=0 or 'error' in r or not r['files'] or
    not all(f['match'] for f in r['files']) for r in report):
    raise SystemExit('Batch reproduction failed')
