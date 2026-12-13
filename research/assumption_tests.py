"""Exploratory sensitivity checks using private copies of the integrated script."""
from pathlib import Path
import shutil, subprocess, sys, tempfile
import pandas as pd

root=Path(__file__).resolve().parents[1]
source=(root/'science-integrated/run.py').read_text()
ages=pd.read_csv(root/'science-v4/people.csv').set_index('person_id').age
for case,old,new,count in [('retirement threshold beyond horizon','age>=67','age>=167',2),
                           ('native coefficient 0.40','[0,.15,.3,.25]','[0,.15,.3,.40]',1)]:
    assert source.count(old)==count
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)
        for f in ['science-v4/people.csv','science-v4/relationships.csv','science-v5/extensions.sqlite']:
            (t/f).parent.mkdir(exist_ok=True)
            shutil.copyfile(root/f,t/f)
        out=t/'science-integrated'
        out.mkdir()
        (out/'run.py').write_text(source.replace(old,new))
        subprocess.run([sys.executable,str(out/'run.py')],check=True,stdout=subprocess.DEVNULL)
        df=pd.read_csv(out/'endpoints.csv').query('efficiency==1')
        by_person=df.groupby(['person_id','policy']).utility.mean().unstack()
        delta=by_person.Adaptive-by_person['Human-led']
        print(case,by_person.mean()*100,'Age 66+ mean gap',100*delta[ages>=66].mean())
