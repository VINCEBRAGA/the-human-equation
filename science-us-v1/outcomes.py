"""Finish us_population.sqlite: per-person Human Equation results, field dictionary, sources and validation.
Usage: python outcomes.py [repo_root]   (after generate.py and validate.py)
value = 100 * sum(weight_d * outcome_d) over seven dimensions at year 10; gain = value minus the same person's Human-led value."""
import sys,sqlite3,tempfile,subprocess,gzip,shutil; from pathlib import Path
import numpy as np,pandas as pd
P=Path(__file__).resolve().parent; ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P.parent
import re
src=(P/'run_us_model.py').read_text(); ns={}; m=re.search(r"MASK='[^']*'",src).group(0); exec(m,ns)
for l in src.splitlines():
    if l.startswith(('FIX=','SPEND=','EFF=')): exec(l,ns)
s=(ROOT/'science-integrated/run.py').read_text()
for a,b in ns['FIX']+ns['SPEND']+ns['EFF']+[("ends.extend(zip(","np.savez(P/f'd{policy}.npz',w=w,x=outcomes,u=utility,h=total,ids=np.array(ids,dtype=str)); ends.extend(zip(")]: assert s.count(a)==1,a; s=s.replace(a,b)
DB=P/'us_population.sqlite'; DIM='meaning money wellbeing connection growth freedom contribution'.split(); MODES=['Human-led','AI-Enabled','AI-First','AI-Native','Adaptive']
with tempfile.TemporaryDirectory() as t:
    t=Path(t); [(t/x).mkdir() for x in ['science-v4','science-v5','science-integrated']]; shutil.copy(P/'people.csv',t/'science-v4'); shutil.copy(P/'relationships.csv',t/'science-v4'); shutil.copy(DB,t/'science-v5/extensions.sqlite'); (t/'science-integrated/run.py').write_text(s)
    q=subprocess.run([sys.executable,str(t/'science-integrated/run.py')],capture_output=True,text=True); assert q.returncode==0,q.stderr[-1500:]
    Z=[np.load(t/f'science-integrated/d{k}.npz') for k in range(5)]; out=[]; h=Z[0]['u']*100
    for k,z in enumerate(Z):
        f=pd.DataFrame(z['x'],columns=DIM); f.insert(0,'strategy',MODES[k]); f.insert(0,'person_id',z['ids']); f['hours_released']=z['h']; f['value']=z['u']*100; f['gain']=f.value-h; out.append(f)
    W=pd.DataFrame(Z[0]['w'],columns=DIM); W.insert(0,'person_id',Z[0]['ids'])
o=pd.concat(out); db=sqlite3.connect(DB); db.execute('pragma foreign_keys=on')
for x in ['strategy_outcome','final_weight','field_dictionary','source','validation','dataset_info']: db.execute(f'drop table if exists {x}')
db.execute('drop view if exists human_equation')
c01=', '.join(f'{x} REAL NOT NULL CHECK({x} BETWEEN 0 AND 1)' for x in DIM)
db.executescript(f'''CREATE TABLE strategy_outcome(person_id TEXT NOT NULL REFERENCES person, strategy TEXT NOT NULL CHECK(strategy IN ('Human-led','AI-Enabled','AI-First','AI-Native','Adaptive')), {c01}, hours_released REAL NOT NULL, value REAL NOT NULL CHECK(value BETWEEN 0 AND 100), gain REAL NOT NULL, PRIMARY KEY(person_id,strategy));
CREATE TABLE final_weight(person_id TEXT PRIMARY KEY NOT NULL REFERENCES person, {c01});
CREATE TABLE field_dictionary(table_name TEXT NOT NULL, field TEXT NOT NULL, status TEXT NOT NULL, meaning TEXT NOT NULL, PRIMARY KEY(table_name,field));
CREATE TABLE source(id TEXT PRIMARY KEY NOT NULL, url TEXT NOT NULL);
CREATE TABLE validation(role TEXT NOT NULL, statistic TEXT PRIMARY KEY NOT NULL, published REAL NOT NULL, synthetic REAL NOT NULL, source TEXT NOT NULL REFERENCES source(id));
CREATE TABLE dataset_info(key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL);
CREATE VIEW human_equation AS SELECT o.person_id, o.strategy, o.value AS stored_value, 100*({'+'.join(f'w.{x}*o.{x}' for x in DIM)}) AS equation_value, o.gain FROM strategy_outcome o JOIN final_weight w USING(person_id);''')
put=lambda t,d:db.executemany(f"insert into {t} values({','.join('?'*d.shape[1])})",d.astype(object).to_numpy().tolist())
put('strategy_outcome',o[['person_id','strategy',*DIM,'hours_released','value','gain']]); put('final_weight',W)
FD=pd.read_csv(P/'field_dictionary.csv'); put('field_dictionary',FD); put('source',pd.read_csv(P/'sources.csv')); put('validation',pd.read_csv(P/'validation.csv')[['role','statistic','published','synthetic','source']])
put('dataset_info',pd.DataFrame([('name','US synthetic adult population'),('version','1.1'),('people','10,000 fictional adults; no real person is represented'),('licence','CC BY 4.0'),('attribution','The Human Equation, VINCEBRAGA (2026), US synthetic adult population v1.1'),('repository','https://github.com/VINCEBRAGA/the-human-equation'),('review_status','Independent scientific review pending'),('not_for','Prediction, scoring or advice about any individual; fairness claims'),('model_run','Integrated model, 120 months, seed 2034, efficiency 1, retirement applied once, US spending rule'),('rebuild','python generate.py; python validate.py; python outcomes.py')])); db.execute('create index ix_outcome_strategy on strategy_outcome(strategy)'); db.execute('pragma user_version=11'); db.commit()
miss=[(t,r[1]) for (t,) in db.execute("select name from sqlite_master where type in ('table','view')").fetchall() if t!='sqlite_sequence' for r in db.execute(f'pragma table_info({t})') if not db.execute('select 1 from field_dictionary where table_name=? and field=?',(t,r[1])).fetchone()]
assert not miss,miss; err=db.execute('select max(abs(stored_value-equation_value)) from human_equation').fetchone()[0]; assert err<1e-9,err
assert db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall()
db.execute('vacuum'); db.close(); data=DB.read_bytes(); (P/'us_population.sqlite.gz').write_bytes(gzip.compress(data,9,mtime=0)); print('equation error',err,'rows',len(o),'MB',round(len(data)/1e6),'gz',round((P/'us_population.sqlite.gz').stat().st_size/1e6)); print(o.groupby('strategy')[['value','gain']].mean().round(2)); 
