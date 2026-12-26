"""Recompute PR 51's final week 52 in temporary directories from a trusted pinned checkout.
Usage: python -B replay52.py /path/to/PR51-checkout
"""
import json
from pathlib import Path
import sys
import tempfile

import pandas as pd

root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'science-us-v2'))
import corrections as c
import priorities as w
q=c.params()
rows=pd.read_csv(root/'science-us-v2/cohort_values.csv').query('week==52').set_index('cohort')
mods=[*c.base(q['savings_scale']),*c.saved(q['work_time_kept']),*c.flat(q['monthly_fee_usd']),*c.health(q['connection_health'])]
for seed in range(3000,3020):
    with tempfile.TemporaryDirectory() as temp:
        folder=c.cohort(temp,1000,seed)
        w.write(folder,w.draw(1000,seed))
        u=c.v2.model(folder,mods,(2034,))['u'][0]
        actual=(u[4]-u[0]).mean()
        expected=rows.loc[seed,'us_final']
        if abs(actual-expected)>.00000051:
            raise ValueError((seed,actual,expected))
        print(seed,round(actual,6),flush=True)
