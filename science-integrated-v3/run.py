"""Best plan: a decision rule aligned with U. Usage: python science-integrated-v3/run.py   (from the repository root)

The existing Adaptive rule scores each month with a proxy that differs from U, the value it is judged on.
Here each person instead picks one plan at the start: a preferred mode for each of four activities (4^4 = 256
plans, including all Human-led). The plan with the highest average simulated year-10 U is chosen;
among plans within 0.01 points, minimize the sum of preferred mode codes, then take the first in PLANS.

No hindsight: plans are chosen on PLAN seeds with income shocks reassigned between comparable people, then
judged on different TEST seeds with each person's own shocks. Monthly access, privacy and cash limits still apply
and force Human-led when they fail. A plan is not revised during the ten years, so this is not a full optimum.
"""
import gzip, importlib.util, itertools, sys, tempfile, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
spec = importlib.util.spec_from_file_location('v2', ROOT/'science-integrated-v2/run.py'); v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)
PLANS = np.array(list(itertools.product(range(4), repeat=4)))   # work, learn, social, care
PLAN_SEEDS = (7001, 7002, 7003, 7004); TEST_SEEDS = (2034, 2035, 2036); TIE = .01   # points on the 0–100 scale
EXTRA_SEEDS = tuple(range(3000, 3020)); ACTS = ['work', 'learn', 'social', 'care']
SHUFFLE = '''
g_=p.employed.values if 'employed' in p else np.zeros(n,int); q_=np.random.default_rng(PLANNING); own_=shock.copy()
for v_ in np.unique(g_): i_=np.flatnonzero(g_==v_); shock[:,i_]=own_[:,q_.permutation(i_)]
'''

def privacy_term(c):
    """Lower the freedom outcome by c x the person's total modeled privacy cost across the four activities.
    .04 is the credit the model gives freedom per released hour. Adaptive weights privacy and time differently
    for each person. The coefficient does not imply a one-for-one exchange. It is an assumption, tested here at 2x and 4x."""
    return [('+.04*total-.08*delegation)', f'+.04*total-.08*delegation-{c!r}*np.take_along_axis(privacy,choice[:,:,None],2)[:,:,0].sum(1))')]

def simulate(root, fixes, seed, policies, plans, planning=None):
    """Final U (points), released hours and AI adoption for each policy id. Ids 0-4 are the original policies."""
    src = (ROOT/'science-integrated/run.py').read_text(); src = src[:src.index("cols=['seed'")]
    setup = [('P=Path(__file__).parent; root=P.parent', f'root=Path({str(root)!r})'), ('for seed in [2034,2035,2036]', f'for seed in [{seed}]'),
             ('for eff in [.7,1,1.3]:', 'for eff in [1.0]:'), ("'Adaptive']", "'Adaptive']+['Plan']*300"), ('for policy in range(5):', 'for policy in POL:'),
             ('np.where(allowed[:,:,policy],policy,0)', '(np.where(np.take_along_axis(allowed,PLAN[policy][:,:,None],2)[:,:,0],PLAN[policy],0) if policy>4 else np.where(allowed[:,:,policy],policy,0))'),
             ('ends.extend(zip([seed]*n,[eff]*n,[modes[policy]]*n,ids,utility))', 'REC[policy]=(utility*100,total.copy(),(choice>0).mean(1))'),
             ('q.close();', 'q.close(); exec(SHUFFLE) if PLANNING else None;')]
    for old, new in [*setup, *fixes]:
        assert src.count(old) == 1, (old, src.count(old)); src = src.replace(old, new)
    ns = dict(REC={}, POL=list(policies), PLAN=plans, PLANNING=planning, SHUFFLE=SHUFFLE); exec(compile(src, 'integrated_v3', 'exec'), ns)
    assert max(c[3] for c in ns['checks']) < 1e-9 and max(c[4] for c in ns['checks']) < 1e-3 and not any(c[5] for c in ns['checks'])
    return ns['REC'], ns['p']

def job(a):
    root, fixes, seed, ids, n = a
    rec, _ = simulate(root, fixes, seed, ids, {i: np.tile(PLANS[i-5], (n, 1)) for i in ids}, planning=seed)
    return seed, ids, np.array([rec[i][0] for i in ids])

def choose(root, fixes, n, seeds=PLAN_SEEDS):
    chunks = np.array_split(np.arange(5, 261), 8); total = np.zeros((256, n))
    with get_context('fork').Pool(2) as pool:
        for _, ids, u in pool.imap_unordered(job, [(root, fixes, s, list(map(int, c)), n) for s in seeds for c in chunks]): total[np.array(ids)-5] += u
    mean = total/len(seeds)
    return select_plans(mean), mean

def select_plans(mean):
    """Break near ties by mode-code sum and then lexicographic plan order."""
    near = mean >= mean.max(0) - TIE
    return PLANS[np.where(near, PLANS.sum(1)[:, None], 99).argmin(0)]

def planning_gains(est, best):
    """Mean gains over the all-human plan, after and before the tie rule."""
    indices = np.ravel_multi_index(best.T, (4,) * 4)
    selected = est[indices, np.arange(est.shape[1])]
    return (selected - est[0]).mean(), (est.max(0) - est[0]).mean()

def report(pop, name, root, fixes, plan_seeds=PLAN_SEEDS, test_seeds=TEST_SEEDS, extra_seeds=EXTRA_SEEDS):
    print('\n==', pop, '|', name, flush=True); t = time.time(); n = len(pd.read_csv(root/'science-v4/people.csv', usecols=['person_id'])); best, est = choose(root, fixes, n, plan_seeds); common = PLANS[est.mean(1).argmax()]
    chosen_gain, maximum_gain = planning_gains(est, best)
    R = [simulate(root, fixes, s, [0, 1, 2, 3, 4, 5, 6], {5: best, 6: np.tile(common, (n, 1))})[0] for s in test_seeds]
    X = np.array([[r[k][0].mean() for k in range(7)] for r in (simulate(root, fixes, s, [0, 1, 2, 3, 4, 5, 6], {5: best, 6: np.tile(common, (n, 1))})[0] for s in extra_seeds)]); X = X-X[:, :1]
    U = np.array([[r[k][0] for k in range(7)] for r in R]); g = U-U[:, :1]; rows = []
    for k, lab in [(1, 'AI-Enabled'), (2, 'AI-First'), (3, 'AI-Native'), (4, 'Adaptive'), (5, 'Best plan'), (6, 'Same plan for everyone')]:
        x = g[:, k]; rows.append(dict(population=pop, version=name, policy=lab, gain=x.mean(), gain_low_other_seeds=X[:, k].min(), gain_high_other_seeds=X[:, k].max(), ahead=(x > .01).mean(), about_equal=(abs(x) <= .01).mean(), behind=(x < -.01).mean(), mean_when_behind=x[x < -.01].mean() if (x < -.01).any() else 0,
              worst_1pct=np.quantile(x, .01), hours_released=np.mean([r[k][1].mean() for r in R]), ai_adoption=np.mean([r[k][2].mean() for r in R]), gain_expected_when_planning=chosen_gain if k == 5 else np.nan, max_candidate_gain=maximum_gain if k == 5 else np.nan))
    use = [dict(population=pop, version=name, activity=a, **{m: (best[:, j] == i).mean() for i, m in enumerate(v2.MODES[:4])}) for j, a in enumerate(ACTS)]
    print(pd.DataFrame(rows).drop(columns=['population', 'version']).round(3).to_string(), '\n', pd.DataFrame(use).round(3).to_string(), '\nall Human-led plan:', (best == 0).all(1).mean(), 'common plan', common, 'seconds', round(time.time()-t), flush=True)
    return rows, use

def scales(pop):
    r = pd.read_csv(ROOT/'science-integrated-v2/results.csv').query('population==@pop').set_index('version').savings_scale
    return r['all fixes (v2)'], r['v2, 10% work saving']

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'; rows, use = [], []
    def add(*a, **k): r, u = report(*a, **k); rows.extend(r); use.extend(u)
    if which in ('all', 'original'):
        k, k10 = scales('Original 1,000'); F = [*v2.FIX1, *v2.FIX2]
        add('Original 1,000', 'v1 model', ROOT, []); add('Original 1,000', 'v2 model', ROOT, [*F, *v2.fix3(float(k))])
        for c, lab in [(.04, ''), (.08, ' x2'), (.16, ' x4')]: add('Original 1,000', 'v2 model + privacy'+lab, ROOT, [*F, *v2.fix3(float(k)), *privacy_term(c)])
        add('Original 1,000', 'v2 model, 10% work saving', ROOT, [*F, *v2.fix3(float(k10))])
    if which in ('all', 'us'):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); us = ROOT/'science-us-v1'; [(t/d).mkdir() for d in ('science-v4', 'science-v5')]
            for f in ('people.csv', 'relationships.csv'): (t/'science-v4'/f).write_bytes((us/f).read_bytes())
            (t/'science-v5/extensions.sqlite').write_bytes(gzip.decompress((us/'us_population.sqlite.gz').read_bytes())); mask = '((age>=67)&(p.age.values<67)&(p.employed.values==1))'
            extra = [('np.where(age>=67,.65,1)', f'np.where({mask},.65,1)'), ('np.where(age>=67,.5,1)', f'np.where({mask},.5,1)'),
                     ('shock[row[1]-1,ix[row[0]]]=row[2]', 'shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])'), ('inc*(.85+.12*p.care.values)', 'inc*p.spend_ratio.values')]
            for lab, more in [('v2 model', []), ('v2 model + privacy', privacy_term(.04))]:
                add('US', lab, t, [*extra, *v2.FIX1, *v2.fix3(float(scales('US')[0])), *more], plan_seeds=PLAN_SEEDS[:2], extra_seeds=EXTRA_SEEDS[:5])
    pd.DataFrame(rows).to_csv(HERE/f'results-{which}.csv', index=False, float_format='%.6f'); pd.DataFrame(use).to_csv(HERE/f'plans-{which}.csv', index=False, float_format='%.6f')
