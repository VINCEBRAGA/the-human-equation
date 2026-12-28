"""Three evidence-based corrections to the core model, as exact text replacements on the frozen sources.

R  Saved work time   Only a share R of work time saved by AI becomes personal time; the rest goes back to work.
F  Flat fee          One monthly subscription in dollars if any activity uses AI, not a share of income.
B  Connection        Being better connected raises the level that health drifts toward.

Central values and ranges are in params.json. Sources are in README.md. Nothing in the original folders is changed.
"""
import gzip, importlib.util, json, sys, tempfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
v2 = load('v2', ROOT/'science-integrated-v2/run.py'); v3 = load('v3', ROOT/'science-integrated-v3/run.py')
sys.path.insert(0, str(ROOT/'science-us-v1'))

R, FEE = .10, 20.                      # central values
R_RANGE, FEE_RANGE = (0., .5), (0., 60.)
D, D_RANGE = .2235, (0., .3568)        # ln(odds ratio) x sqrt(3)/pi for odds ratios of 1.50, 1.00 and 1.91

# US adjustments already used by science-us-v1 and science-evidence
MASK = '((age>=67)&(p.age.values<67)&(p.employed.values==1))'
US = [('np.where(age>=67,.65,1)', f'np.where({MASK},.65,1)'), ('np.where(age>=67,.5,1)', f'np.where({MASK},.5,1)'),
      ('shock[row[1]-1,ix[row[0]]]=row[2]', 'shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])'),
      ('inc*(.85+.12*p.care.values)', 'inc*p.spend_ratio.values')]

# Corrections to science-integrated/run.py
def saved(r): return [('released=np.maximum(released,0);', f'released=np.maximum(released,0); released[:,0]*={r!r};')]
def flat(fee): return [('fees=T.fee.values.reshape(n,4,4)', f'fees=np.where(np.arange(4)[None,None,:]>0,{fee!r}/4,0)*np.ones((n,4,1))'),
                       ('fee=np.take_along_axis(fees,choice[:,:,None],2)[:,:,0].sum(1);', f'fee={fee!r}*(choice>0).any(1);')]
def health(b): return [('clip(.6+.05*rest)', f'clip(.6+.05*rest+{b!r}*(conn-p.support.values.mean()))')]
def base(k): return [*US, *v2.FIX1, *v2.fix3(k), *v3.privacy_term(.04)]
# Sensitivity: the Adaptive rule values only the work time a person keeps
def aware(r): return [('benefit=net*(w[:,2]+w[:,3]+w[:,4])[:,None,None]', f'benefit=net*np.array([{r!r},1,1,1])[None,:,None]*(w[:,2]+w[:,3]+w[:,4])[:,None,None]')]

# The same corrections in science-v4/build.py, which feeds experiments 7, 10, 14, 25, 29 and 32
def history(eff, r, fee, b):
    return [('efficiency=.35', f'efficiency={eff!r}'), ("inc=p.income.values/12*np.where(age>=67,.65,1); work=p.hours_work.values*np.where(age>=67,.5,1)",
             f"inc=p.income.values/12*np.where({MASK},.65,1); work=p.hours_work.values*np.where({MASK},.5,1)"),
            ("price=inc[:,None]*par['fee']*np.array([0,.3,.7,1])[m]/4", f'price=np.full((n,1),{fee!r}/4*(m>0))'),
            ('released=potential*avail; fees=(price*active).sum(1)', f'released=potential*avail; released[:,0]*={r!r}; fees={fee!r}*active.any(1)'),
            ('health=clip(health+.015*(.7-health)', f'health=clip(health+.015*(.7+{b!r}*(conn-p.support.values.mean())-health)'),
            ('expense=inc*(.85+.12*p.care.values)', 'expense=inc*p.spend_ratio.values')]
NO_STRESS = [('for seed in [2026,2027,2028]:', 'for seed in []:')]
def patch(src, fixes):
    for a, b in fixes:
        assert src.count(a) == 1, (a, src.count(a)); src = src.replace(a, b)
    return src

def cohort(folder, n=1000, seed=3000):
    """Write a US population where the frozen scripts expect their inputs."""
    from generate import build
    t = Path(folder); [(t/d).mkdir(parents=True, exist_ok=True) for d in ('science-v4', 'science-v5')]
    build(n, seed, t/'science-v4'); (t/'science-v4/us_population.sqlite').replace(t/'science-v5/extensions.sqlite'); return t
def full(folder):
    t = Path(folder); us = ROOT/'science-us-v1'; [(t/d).mkdir(parents=True, exist_ok=True) for d in ('science-v4', 'science-v5')]
    for f in ('people.csv', 'relationships.csv'): (t/'science-v4'/f).write_bytes((us/f).read_bytes())
    (t/'science-v5/extensions.sqlite').write_bytes(gzip.decompress((us/'us_population.sqlite.gz').read_bytes())); return t

def effect(root, k, b):
    """Extra health gap, in standard deviations, between better and less connected people after ten years without AI."""
    f = [*base(k), *flat(FEE), *saved(R)]
    x0, x1 = (v2.model(root, [*f, *health(z)], (2034,))['x'][0, 0] for z in (0., b))
    hi = x0[:, 3] > np.median(x0[:, 3]); gap = lambda x: x[hi, 2].mean()-x[~hi, 2].mean()
    return (gap(x1)-gap(x0))/x0[:, 2].std()

def history_saving(p, eff):
    """Work time saved per adopter in science-v4, averaged over its three AI modes at baseline digital skill."""
    a = p[p.hours_work > 0]; pot = lambda f: eff*a.digital*f; use = lambda f: (pot(f)*a.hours_work > .04)*a.access
    s = [(pot(f)*use(f)).sum() for f in (.65, 1, .8)]; return sum(s)/sum(use(f).sum() for f in (.65, 1, .8))

def calibrate():
    """Solve the three scales once on the 10,000-person population, then freeze them in params.json."""
    with tempfile.TemporaryDirectory() as t:
        t = full(t); import pandas as pd; p = pd.read_csv(t/'science-v4/people.csv')
        k = v2.calibrate(t, [*US, *v2.FIX1, *v3.privacy_term(.04), *flat(FEE)])
        def solve(d):
            lo, hi = 0., 2.
            for _ in range(12):
                m = (lo+hi)/2; lo, hi = (m, hi) if effect(t, k, m) < d else (lo, m)
            return round((lo+hi)/2, 3)
        lo, hi = .01, 1.
        for _ in range(30):
            m = (lo+hi)/2; lo, hi = (m, hi) if history_saving(p, m) < v2.TARGET else (lo, m)
        out = dict(savings_scale=k, history_efficiency=round((lo+hi)/2, 4), work_time_kept=R, work_time_kept_range=R_RANGE, monthly_fee_usd=FEE,
                   monthly_fee_range=FEE_RANGE, connection_health=solve(D), connection_health_range=[0., solve(D_RANGE[1])],
                   health_gap_target_sd=D, work_saving_target=v2.TARGET)
    (HERE/'params.json').write_text(json.dumps(out, indent=2)+'\n'); return out
def params(): return json.loads((HERE/'params.json').read_text())

if __name__ == '__main__': print(calibrate())
