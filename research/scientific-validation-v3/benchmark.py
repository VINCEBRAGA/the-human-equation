"""Reference predictions for the seven forced choices. Synthetic only. No human input."""
import ast
import csv
import hashlib
import io
import json
from itertools import product
from pathlib import Path
import sys

import numpy as np


def design(base):
    def read(name, digest):
        raw = (base / 'beta' / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f'Unreviewed {name}. Freeze a new instrument version.')
        return raw.decode()
    js = read('profile.js', '1848144fb8ce86124791ca878726a832e44adee92384d572df6f2d808c7edf84')
    cards = read('profiles-data.js','3daf272c19fc01170be512a1fcb20e22ef9bec237fe27e38da607da409b6445b')
    names = [r['picks'][0].lower() for r in json.JSONDecoder().raw_decode(cards.split('const heProfiles = ')[1])[0][:7]]
    qs = ast.literal_eval(js.split('const questions=')[1].split('\n]')[0]+']')
    opts = np.array([[v for v, _ in row[1:]] for row in qs])
    if opts.shape != (7, 3) or any(set(col) != set(range(7)) for col in opts.T):
        raise ValueError('Unexpected question design')
    return names, opts


def table(base, pr):
    names, opts = design(base)
    sys.path.insert(0, str(pr / 'science-us-v2'))
    import priorities as model
    indices = [model.DIMS.index(n) for n in names]
    sd = model.SPREAD[1]
    center = model.shift(model.averages(), sd)
    weights = np.vstack([np.exp(center + np.random.default_rng([77, seed]).normal(size=(1000, 7))*sd)
                         for seed in range(3000,3020)])[:,indices]
    # Scale cancels when choosing among a question's three options.
    w = weights[:,opts]
    u = np.random.default_rng(20261226).random(w.shape[:2])
    soft = (u[:,:,None] > np.cumsum(w / w.sum(2, keepdims=True),axis=2)).sum(2)
    groups = {'uniform_exact':np.array(list(product(range(3),repeat=7))),
              'highest_weight':w.argmax(2), 'proportional':soft}
    output = io.StringIO()
    csvout = csv.writer(output, lineterminator='\n')
    csvout.writerow(['rule','patterns_or_draws','item','option','dimension','count','share'])
    for key, choices in groups.items():
        def add(item, option, dimension, n):
            csvout.writerow([key,len(choices),item,option,dimension,n,f'{n/len(choices):.6f}'])
        for i, row in enumerate(opts):
            for j, d in enumerate(row):
                add(i+1, 'ABC'[j], names[d], int((choices[:,i]==j).sum()))
        picked = opts[np.arange(7),choices]
        tally = (picked[:,:,None]==np.arange(7)).sum(1)
        tied = (tally==tally.max(1,keepdims=True)).sum(1)>1
        add('lead_tie','any','all',int(tied.sum()))
        if key=='uniform_exact' and tied.sum()!=1200:
            raise ValueError('Structural tie count changed')
        if key=='highest_weight' and tied.any():
            raise ValueError('Strict ordering should have a unique lead for this design')
    return output.getvalue()


if __name__ == '__main__':
    sys.stdout.write(table(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()))
