"""World Values Survey tests. Follows TEST-PLAN.md in this folder. Writes country-level summaries only, never person records.
Usage: python science-global-v1/wvs/analyze.py /path/to/WVS_Cross-National_Wave_7_csv_v6_0.csv
The survey file is free for non-profit use, must be cited, and must not be redistributed. Do not add it to this repository."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
import build as B, test_universal as T
X = ['health', 'freedom', 'finances']; Y = 'life_satisfaction'; ALL = X+[Y]; NOTE = {}

def load(path):
    d = pd.read_csv(path, usecols=['B_COUNTRY_ALPHA', 'W_WEIGHT', 'A_YEAR', 'Q47', 'Q48', 'Q49', 'Q50', 'Q260', 'Q262'], low_memory=False).rename(columns=dict(B_COUNTRY_ALPHA='iso3', W_WEIGHT='w', A_YEAR='year'))
    q = d[['Q47', 'Q48', 'Q49', 'Q50']].where(lambda v: v > 0)
    d['health'] = (5-q.Q47)*2.5; d['freedom'], d[Y], d['finances'] = ((q[c]-1)*10/9 for c in ('Q48', 'Q49', 'Q50')); return d
def wmean(x, w): return np.average(x, weights=w)
def moments(g):
    """Weighted means, spreads and correlations of people who answered all four questions."""
    g = g.dropna(subset=ALL); v, w = g[ALL].to_numpy(), g.w.to_numpy()/g.w.sum(); m = w@v; c = (v-m).T*w@(v-m); s = np.sqrt(c.diagonal()); return m, s, c/np.outer(s, s), len(g)
def r2(p, y, w): p, y = p-wmean(p, w), y-wmean(y, w); return wmean(p*y, w)**2/(wmean(p*p, w)*wmean(y*y, w))
def weights(C): return np.linalg.solve(C[:3, :3], C[:3, 3])

def equation(d, M):
    out = []
    for iso, g in d.groupby('iso3'):
        g = g.dropna(subset=ALL); m, s, C, n = M[iso]; z = (g[X].to_numpy()-m[:3])/s[:3]; y, w = g[Y].to_numpy(), g.w.to_numpy()
        shared = weights(np.mean([M[k][2] for k in M if k != iso], 0)); fold = np.random.default_rng(7).permutation(n) % 5; p = np.empty(n)
        for f in range(5):
            tr = fold != f; q = g.iloc[tr]; p[~tr] = z[~tr]@weights(moments(q)[2])
        b = weights(C); out.append(dict(iso3=iso, people=n, own=r2(p, y, w), shared=r2(z@shared, y, w), equal=r2(z.sum(1), y, w), **{f'weight_{k}': v for k, v in zip(X, b)}))
    e = pd.DataFrame(out); e['shared_kept'], e['equal_kept'] = e.shared/e.own, e.equal/e.own; return e
def predictability(S):
    f = pd.read_csv(HERE/'country_facts_2019.csv').set_index('iso3').dropna(); k = S.index.intersection(f.index); x = np.c_[np.log(f.loc[k].gdp_ppp_2019), f.loc[k].life_expectancy_2019]; out = []
    for c in ALL:
        y = S.loc[k, c+'_mean'].to_numpy(); P = pd.DataFrame([T.predict(np.delete(x, i, 0), np.delete(y, i), x[i]) for i in range(len(y))]); e = P.sub(y, axis=0).abs(); mae = e.mean()
        for m in 'BC': gain, wins = 100*(1-mae[m]/mae.A), 100*(e[m] < e.A).mean(); out.append(dict(question=c, model=m, countries=len(y), baseline_error=mae.A, model_error=mae[m], error_cut_pct=gain, wins_pct=wins, passes=bool(gain >= 20 and wins >= 60), r_log_income=np.corrcoef(x[:, 0], y)[0, 1]))
    return pd.DataFrame(out)
def gfs_links():
    P = np.eye(12)
    for r in pd.read_csv(B.S/'links.csv').itertuples(): i, j = B.ITEMS.index(r.a), B.ITEMS.index(r.b); P[i, j] = P[j, i] = -r.partial
    V = np.linalg.inv(P); V /= np.sqrt(np.outer(V.diagonal(), V.diagonal())); g = lambda a, b: V[B.ITEMS.index(a), B.ITEMS.index(b)]; return {(Y, 'health'): g('LS', 'PH'), (Y, 'finances'): g('LS', 'E'), ('health', 'finances'): g('PH', 'E')}

if __name__ == '__main__':
    d = load(sys.argv[1]); M = {k: moments(g) for k, g in d.groupby('iso3')}
    S = pd.DataFrame({k: {'people': m[3], 'year': int(d[d.iso3 == k].year.min()), **{c+'_mean': m[0][i] for i, c in enumerate(ALL)}, **{c+'_sd': m[1][i] for i, c in enumerate(ALL)}, **{f'r_{a}_{b}': m[2][ALL.index(a), ALL.index(b)] for a, b in [(Y, 'health'), (Y, 'freedom'), (Y, 'finances'), ('health', 'freedom'), ('health', 'finances'), ('freedom', 'finances')]}} for k, m in M.items()}).T; S.index.name = 'iso3'
    k = S.index.intersection(T.D.index); rho = S.loc[k].health_mean.corr(T.D.loc[k].health_mean, method='spearman'); L = [dict(check='Country averages, health (rank correlation)', wvs=rho, flourishing=np.nan, countries=len(k), passes=rho >= .5)]
    for (a, b), v in gfs_links().items(): x = S[f'r_{a}_{b}'].astype(float); L.append(dict(check=f'Link: {a} and {b}', wvs=x.median(), flourishing=v, countries=len(x), passes=bool(x.median()*v > 0 and abs(x.median()-v) <= .15)))
    L = pd.DataFrame(L); P = predictability(S); E = equation(d, M); kw = dict(float_format='%.4f')
    S.to_csv(HERE/'country_summary.csv', **kw); L.to_csv(HERE/'agreement.csv', index=False, **kw); P.to_csv(HERE/'predictability.csv', index=False, **kw); E.to_csv(HERE/'equation.csv', index=False, **kw)
    print(L.round(2).to_string(index=False)); print(P.round(2).to_string(index=False)); print(E.describe().round(3).to_string())
    for c in ('shared', 'equal'): q = 100*(E[c+'_kept'] >= .9).mean(); print(c, f'keeps 90% in {q:.0f}% of countries', 'PASS' if q >= 80 else 'FAIL', E.nsmallest(5, c+'_kept')[['iso3', 'own', c, c+'_kept']].round(2).values.tolist())
    print(S.loc[['PHL', 'IDN', 'USA', 'KEN', 'BRA']].T.astype(float).round(2).to_string()); print(S.filter(like='r_').astype(float).describe().round(2).to_string()); print(E.set_index('iso3').loc[['PHL', 'IDN', 'USA', 'KEN', 'BRA']].round(2).to_string())
