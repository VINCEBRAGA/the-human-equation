"""Evidence-informed scenarios on models v2 and v3 privacy. Usage: python science-evidence/scenarios.py
Writes data/scenario.csv. Each scenario replaces one assumption with a value or rule suggested by a source."""
import gzip, importlib.util, tempfile
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
v2 = load('v2', ROOT/'science-integrated-v2/run.py'); v3 = load('v3', ROOT/'science-integrated-v3/run.py')
keep = lambda c: [('released=np.maximum(released,0);', f'released=np.maximum(released,0); released[:,0]*={c};')]
# A $5 share per activity is the choice proxy and cash gate. Bill the subscription
# once per person-month with any AI choice, even when a subsequent outage occurs.
FLAT = [
    ('fees=T.fee.values.reshape(n,4,4)', 'fees=np.where(np.arange(4)[None,None,:]>0,20/4,0)*np.ones((n,4,1))'),
    ('fee=np.take_along_axis(fees,choice[:,:,None],2)[:,:,0].sum(1);', 'fee=20.0*(choice>0).any(1);'),
]
CASES = [('reference (v2 + privacy)', [], ''), ('half of saved work time goes back to work', keep(.5), 'EV02 EV03'),
         ('all saved work time goes back to work', keep(0), 'EV02 EV03')]
def go(pop, root, base, cases, seeds):
    out = []
    for name, extra, ev in cases:
        u = v2.model(root, [*base, *extra], seeds)['u']; g = u-u[:, :1]
        out.append(dict(population=pop, scenario=name, evidence=ev, **{m: round(g[:, i].mean(), 4) for i, m in enumerate(v2.MODES) if i}, adaptive_ahead=round((g[:, 4] > 1e-9).mean(), 4)))
        print(out[-1], flush=True)
    return out
if __name__ == '__main__':
    rows = go('Original 1,000', ROOT, [*v2.FIX1, *v2.FIX2, *v2.fix3(float(v3.scales('Original 1,000')[0])), *v3.privacy_term(.04)], CASES, (2034, 2035, 2036))
    fee4 = [('fees=T.fee.values.reshape(n,4,4)', 'fees=4*T.fee.values.reshape(n,4,4)')]; v2only = [*v2.FIX1, *v2.FIX2, *v2.fix3(float(v3.scales('Original 1,000')[0]))]
    rows += go('Original 1,000', ROOT, v2only, [('v2 without privacy, four times the fee', fee4, '')], (2034, 2035, 2036))
    rows += go('Original 1,000', ROOT, [*v2only, *v3.privacy_term(.04)], [('v2 + privacy, four times the fee', fee4, '')], (2034, 2035, 2036))
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); us = ROOT/'science-us-v1'; [(t/d).mkdir() for d in ('science-v4', 'science-v5')]
        for f in ('people.csv', 'relationships.csv'): (t/'science-v4'/f).write_bytes((us/f).read_bytes())
        (t/'science-v5/extensions.sqlite').write_bytes(gzip.decompress((us/'us_population.sqlite.gz').read_bytes())); mask = '((age>=67)&(p.age.values<67)&(p.employed.values==1))'
        extra = [('np.where(age>=67,.65,1)', f'np.where({mask},.65,1)'), ('np.where(age>=67,.5,1)', f'np.where({mask},.5,1)'),
                 ('shock[row[1]-1,ix[row[0]]]=row[2]', 'shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])'), ('inc*(.85+.12*p.care.values)', 'inc*p.spend_ratio.values')]
        rows += go('US 10,000', t, [*extra, *v2.FIX1, *v2.fix3(float(v3.scales('US')[0])), *v3.privacy_term(.04)],
                   [*CASES, ('flat fee of $20 a month', FLAT, 'EV05'), ('flat fee and all saved work time goes back to work', [*FLAT, *keep(0)], 'EV02 EV03 EV05')], (2034,))
    pd.DataFrame(rows).to_csv(HERE/'data/scenario.csv', index=False)
