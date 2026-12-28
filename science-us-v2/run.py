"""Rerun all 52 experiments on US populations: original model, three corrections, then published priorities.
Usage: python science-us-v2/run.py [cohorts=20] [workers=2]   (about 25 minutes)   All people are fictional."""
import re, shutil, sqlite3, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
import corrections as C, priorities as W
HERE, ROOT = C.HERE, C.ROOT; Q = C.params()
JOBS = ['science-execution/run.py', 'science-validation/validate.py', 'science-batch3/run.py', 'science-batch4/run.py', 'science-batch5/run.py', 'science-corrections/run.py', 'science-corrections2/run.py']
K, KEPT, FEE, BETA = Q['savings_scale'], Q['work_time_kept'], Q['monthly_fee_usd'], Q['connection_health']
r0, r1 = Q['work_time_kept_range']; f0, f1 = Q['monthly_fee_range']; b0, b1 = Q['connection_health_range']
def core(r=KEPT, fee=FEE, b=BETA, k=K): return [*C.base(k), *C.saved(r), *C.flat(fee), *C.health(b)]
RANDOM = {'v2 + privacy (starting point)': C.base(K), '+ saved work time': [*C.base(K), *C.saved(KEPT)], '+ flat fee': [*C.base(K), *C.saved(KEPT), *C.flat(FEE)], '+ connection to health': core()}
FINAL = '+ published priorities (final model)'
PUBLISHED = {FINAL: core(), 'range: no work time kept': core(r=r0), 'range: half of work time kept': core(r=r1), 'range: free AI': core(fee=f0), 'range: $60 a month': core(fee=f1),
    'range: no connection effect': core(b=b0), 'range: strongest connection effect': core(b=b1), 'most favorable to AI': core(r1, f0, b1), 'least favorable to AI': core(r0, f1, b0),
    'Adaptive values only the time kept': [*core(), *C.aware(KEPT)], 'four times the fee ($80)': core(fee=80.), '10% work time saving instead of 5.4%': core(k=K*.10/Q['work_saving_target'])}
PRIORITIES = {'priorities: everyone has the published average': dict(sd=0.), 'priorities: smallest published spread': dict(sd=W.SPREAD[0]), 'priorities: largest published spread': dict(sd=W.SPREAD[2]),
    'priorities: broader match of survey questions': dict(which='broad'), 'priorities: all seven equal': None}

def batch(root, fixes):
    """Run the frozen experiment scripts against root and return their folder."""
    for j in JOBS: (root/j).parent.mkdir(exist_ok=True); shutil.copy(ROOT/j, root/j)
    (root/'science-v4/build.py').write_text(C.patch((ROOT/'science-v4/build.py').read_text(), [*C.NO_STRESS, *fixes]))
    for j in ['science-v4/build.py', *JOBS]:
        q = subprocess.run([sys.executable, '-W', 'ignore', str(root/j)], capture_output=True, text=True)
        if q.returncode: raise RuntimeError(f'{j}\n{q.stderr[-1500:]}')
    (root/'science-v4/life.sqlite').unlink()

def correct_tasks(root):
    """Task records with the survey-based time saving and the flat fee. Setup, checking and privacy costs are unchanged."""
    with sqlite3.connect(root/'science-v5/extensions.sqlite') as c:
        t = pd.read_sql('select rowid as rid, person_id, activity, mode, duration from task', c); h = t[t['mode'] == 0].set_index(['person_id', 'activity']).duration
        human = pd.MultiIndex.from_frame(t[['person_id', 'activity']]).map(h).to_numpy(float); new = human-K*(human-t.duration.to_numpy())
        c.executemany('update task set duration=?, fee=? where rowid=?', zip(new.tolist(), np.where(t['mode'] > 0, FEE/4, 0).tolist(), t.rid.tolist()))

def one(seed):
    from headlines import extract
    with tempfile.TemporaryDirectory() as t:
        t = C.cohort(t, 1000, seed); steps, by = [], {}
        def step(name, f):
            r = C.v2.model(t, f, (2034,)); z = r['u'][0]-r['u'][0, 0]; by[name] = z[4].mean()
            steps.append(dict(cohort=seed, version=name, work_time_saved_pct=100*r['saving'], **{n: z[i].mean() for i, n in enumerate(C.v2.MODES) if i}, adaptive_ahead_pct=100*(z[4] > 1e-9).mean(), adaptive_behind_pct=100*(z[4] < -1e-9).mean())); return r
        # core model first: it takes AI savings from its source text, so the task table must still hold original durations
        old = W.pd.read_csv(t/'science-v4/people.csv')[['weight_'+d for d in W.DIMS]].to_numpy(); new = W.draw(1000, seed)
        for name, f in {'original model, US people': C.US, **RANDOM}.items(): step(name, f)
        W.write(t, new)
        for name, f in PUBLISHED.items():
            r = step(name, f)
            if name == FINAL: dims = dict(zip(C.v2.DIMS, 100*(r['w'][0, 4]*(r['x'][0, 4]-r['x'][0, 0])).mean(0)))
        for name, a in PRIORITIES.items(): W.write(t, np.full((1000, 7), 1/7) if a is None else W.draw(1000, seed, **a)); step(name, core())
        W.write(t, old); batch(t, []); a = extract(t, by['original model, US people'])
        correct_tasks(t); fixes = C.history(Q['history_efficiency'], KEPT, FEE, BETA); batch(t, fixes); b = extract(t, by['+ connection to health'])
        W.write(t, new); batch(t, fixes); c = extract(t, by[FINAL])
    print('done', seed, flush=True); return steps, [dict(cohort=seed, week=w, us_original=a[w], us_corrected=b[w], us_final=c[w]) for w in a], dict(cohort=seed, **dims)

def summarize(rows):
    from headlines import TITLES, extract, status
    e = pd.read_csv(ROOT/'science-integrated/endpoints.csv').query('efficiency==1').pivot(index=['seed', 'person_id'], columns='policy', values='utility')
    pub = extract(ROOT, float((e.Adaptive-e['Human-led']).mean()*100)); d = pd.DataFrame(rows); out = []
    for w, (title, unit, null) in TITLES.items():
        x = d[d.week == w]; m, k, c = x.us_original.mean(), x.us_corrected.mean(), x.us_final.mean(); lo, hi = x.us_final.min(), x.us_final.max()
        out.append(dict(week=w, headline=title, unit=unit, original_1000=pub[w], us_original_model=m, us_corrected=k, us_final=c, low=lo, high=hi, null=null, status=status(pub[w], c, null),
                        people_effect=status(pub[w], m, null), model_effect=status(m, k, null), priorities_effect=status(k, c, null), direction_same_in_all=None if null is None else bool(lo > null or hi < null)))
    return pd.DataFrame(out)

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    with ProcessPoolExecutor(workers) as ex: res = list(ex.map(one, range(3000, 3000+n)))
    S = pd.DataFrame([s for r in res for s in r[0]]); H = [h for r in res for h in r[1]]; D = pd.DataFrame([r[2] for r in res])
    z = S.drop(columns='cohort').groupby('version', sort=False); T = z.mean(); T['adaptive_low'] = z.Adaptive.min(); T['adaptive_high'] = z.Adaptive.max()
    kw = dict(float_format='%.6f'); T.to_csv(HERE/'core_model.csv', **kw); D.to_csv(HERE/'dimensions.csv', index=False, **kw); pd.DataFrame(H).to_csv(HERE/'cohort_values.csv', index=False, **kw)
    summarize(H).to_csv(HERE/'experiments.csv', index=False, **kw); print(T.round(3).to_string()); print(D.mean().round(3).to_string())
