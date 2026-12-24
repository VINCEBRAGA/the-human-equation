"""Integrated model, version 2. Usage: python science-integrated-v2/run.py   (from the repository root)

Reads science-integrated/run.py, applies the three fixes below as text replacements (each must match
exactly, or the run stops) and writes results.csv, dimensions.csv and seeds.csv here. Originals are unchanged.

Fix 1  Contribution and meaning no longer depend on social hours.
       contribution = the person's own baseline care hours / 6; meaning = the person's own baseline purpose.
       Both are held constant: the repository has no evidence on how AI changes them.
Fix 2  Retirement cuts apply only to people who reach 67 during the simulation.
Fix 3  AI time savings are scaled so that net work time saved by adopters averages 5.4% of work hours
       (Bick, Blandin & Deming, St. Louis Fed, November 2024 survey of US workers).
       The 0.15 : 0.30 : 0.25 ratio between modes, and savings outside work, remain assumptions.
"""
import gzip, sqlite3, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
TARGET = .054
MODES = ['Human-led', 'AI-Enabled', 'AI-First', 'AI-Native', 'Adaptive']
DIMS = 'meaning money wellbeing connection growth freedom contribution'.split()

FIX1 = [('.02*(.5*conn+.5*s.mean(1)-purpose)', '.02*(p.purpose.values-purpose)'),
        ('clip(alloc[:,2]/4)])', 'clip(base[:,3]/6)])')]
FIX1_CARE = [FIX1[0], ('clip(alloc[:,2]/4)])', 'clip(alloc[:,3]/6)])')]  # sensitivity: delegated care counts as lost
RET = '((age>=67)&(p.age.values<67))'
FIX2 = [('np.where(age>=67,.65,1)', f'np.where({RET},.65,1)'), ('np.where(age>=67,.5,1)', f'np.where({RET},.5,1)')]
fix3 = lambda k: [('np.array([0,.15,.3,.25])*eff', f'np.array([0,.15,.3,.25])*{k!r}*eff')]

def model(root, fixes=(), seeds=(2034, 2035, 2036), extra=()):
    """Return final utility [seed, person, policy], weights, outcomes and mean net work saving of adopters."""
    src = (ROOT/'science-integrated/run.py').read_text(); src = src[:src.index("cols=['seed'")]
    setup = [('P=Path(__file__).parent; root=P.parent', f'root=Path({str(root)!r})'),
             ('for seed in [2034,2035,2036]', f'for seed in {list(seeds)}'), ('for eff in [.7,1,1.3]:', 'for eff in [1.0]:'),
             ('prev=choice; total=', 'prev=choice; m_=(choice[:,0]>0)&(hours[:,0]>0); SAVE[policy].append((active[m_,0]/hours[m_,0]).sum()); COUNT[policy].append(m_.sum()); total='),
             ('ends.extend(zip(', 'REC[seed,policy]=(utility.copy(),w.copy(),outcomes.copy()); ends.extend(zip(')]
    for old, new in [*setup, *fixes, *extra]:
        assert src.count(old) == 1, (old, src.count(old)); src = src.replace(old, new)
    ns = dict(REC={}, SAVE={k: [] for k in range(5)}, COUNT={k: [] for k in range(5)}); exec(compile(src, 'integrated_v2', 'exec'), ns)
    assert max(c[3] for c in ns['checks']) < 1e-9 and max(c[4] for c in ns['checks']) < 1e-3
    rec = ns['REC']; get = lambda i: np.array([[rec[s, k][i] for k in range(5)] for s in seeds])
    saving = sum(map(sum, (ns['SAVE'][k] for k in (1, 2, 3))))/sum(map(sum, (ns['COUNT'][k] for k in (1, 2, 3))))
    return dict(u=get(0)*100, w=get(1), x=get(2), saving=saving, p=ns['p'])

def calibrate(root, fixes, target=TARGET, extra=(), seeds=(2034,)):
    """Bisection on the savings scale; saving is an average over adopters in the three fixed AI modes."""
    lo, hi = .05, 1.5
    for _ in range(14):
        k = (lo+hi)/2
        if model(root, [*fixes, *fix3(k)], seeds, extra)['saving'] < target: lo = k
        else: hi = k
    return round((lo+hi)/2, 4)

def row(pop, name, r, k=1.):
    g = r['u']-r['u'][:, :1]; a = g[:, 4]
    return dict(population=pop, version=name, savings_scale=k, net_work_saving_pct=100*r['saving'], human_value=r['u'][:, 0].mean(),
                **{m: g[:, i].mean() for i, m in enumerate(MODES) if i}, adaptive_ahead=(a > 1e-9).mean(), adaptive_tied=(abs(a) <= 1e-9).mean(), adaptive_behind=(a < -1e-9).mean())

def suite(pop, root, extra=(), seeds=(2034, 2035, 2036)):
    M = lambda f=(): model(root, f, seeds, extra); rows = [row(pop, 'original', o := M())]
    F2 = [] if pop == 'US' else FIX2   # the US run already applies retirement once
    rows.append(row(pop, 'fix 1 only', M(FIX1)))
    if F2: rows.append(row(pop, 'fix 2 only', M(F2)))
    k0 = calibrate(root, [], extra=extra); rows.append(row(pop, 'fix 3 only', M(fix3(k0)), k0))
    k = calibrate(root, [*FIX1, *F2], extra=extra); allf = [*FIX1, *F2, *fix3(k)]; v2 = M(allf); rows.append(row(pop, 'all fixes (v2)', v2, k))
    rows.append(row(pop, 'v2, delegated care lowers contribution', M([*FIX1_CARE, *F2, *fix3(k)]), k))
    k10 = calibrate(root, [*FIX1, *F2], .10, extra); rows.append(row(pop, 'v2, 10% work saving', M([*FIX1, *F2, *fix3(k10)]), k10))
    rows.append(row(pop, 'v2, no freedom bonus', M([*allf, ('+.04*total', '+0*total')]), k))
    dim = [dict(population=pop, version=n, **dict(zip(DIMS, 100*(r['w'][:, 4]*(r['x'][:, 4]-r['x'][:, 0])).mean((0, 1)))),
                connection_meaning_corr=np.corrcoef(r['x'][0, 0][:, 0], r['x'][0, 0][:, 3])[0, 1],
                connection_contribution_corr=np.corrcoef(r['x'][0, 0][:, 6], r['x'][0, 0][:, 3])[0, 1]) for n, r in [('original', o), ('all fixes (v2)', v2)]]
    return rows, dim, allf, o, v2

if __name__ == '__main__':
    rows, dim, allf, o, v2 = suite('Original 1,000', ROOT)
    old = pd.read_csv(ROOT/'science-integrated/endpoints.csv').query('efficiency==1').pivot(index=['seed', 'person_id'], columns='policy', values='utility')*100
    assert np.allclose(old.Adaptive.to_numpy().reshape(3, -1), o['u'][:, 4]), 'original model not reproduced'
    age = v2['p'].age.to_numpy(); g = (v2['u'][:, 4]-v2['u'][:, 0]).mean(0)
    print('v2 adaptive gain by starting age', {n: round(g[m].mean(), 3) for n, m in {'under 57': age < 57, '57-66': (age >= 57) & (age < 67), '67+': age >= 67}.items()})
    S = range(3000, 3020); r = model(ROOT, allf, S); r0 = model(ROOT, (), S)
    pd.DataFrame(dict(seed=S, original=(r0['u'][:, 4]-r0['u'][:, 0]).mean(1), v2=(r['u'][:, 4]-r['u'][:, 0]).mean(1))).to_csv(HERE/'seeds.csv', index=False)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); us = ROOT/'science-us-v1'
        for d in ('science-v4', 'science-v5'): (t/d).mkdir()
        for f in ('people.csv', 'relationships.csv'): (t/'science-v4'/f).write_bytes((us/f).read_bytes())
        (t/'science-v5/extensions.sqlite').write_bytes(gzip.decompress((us/'us_population.sqlite.gz').read_bytes()))
        mask = '((age>=67)&(p.age.values<67)&(p.employed.values==1))'
        extra = [('np.where(age>=67,.65,1)', f'np.where({mask},.65,1)'), ('np.where(age>=67,.5,1)', f'np.where({mask},.5,1)'),
                 ('shock[row[1]-1,ix[row[0]]]=row[2]', 'shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])'), ('inc*(.85+.12*p.care.values)', 'inc*p.spend_ratio.values')]
        a, b, *_ = suite('US', t, extra, (2034,)); rows += a; dim += b
    R = pd.DataFrame(rows); R.to_csv(HERE/'results.csv', index=False, float_format='%.6f'); D = pd.DataFrame(dim); D.to_csv(HERE/'dimensions.csv', index=False, float_format='%.6f')
    print(R.round(3).to_string()); print(D.round(3).to_string()); print(pd.read_csv(HERE/'seeds.csv').agg(['mean', 'min', 'max']).round(3).to_string())
