"""Checks added after seeing the planned results, so treat them as exploratory. Usage: python .../extra.py /path/to/survey.csv"""
import sys
import numpy as np, pandas as pd
from analyze import HERE, X, Y, ALL, load, moments, r2, weights
if __name__ == '__main__':
    d = load(sys.argv[1]); q = d[d.iso3 == 'IRQ'].dropna(subset=ALL); same = lambda g: 100*(g.finances == g[Y]).mean(); by = d.dropna(subset=ALL).groupby('iso3').apply(same)
    out = [('Iraq: same answer to life satisfaction and finances, %', by['IRQ']), ('Typical country: same answer, %', by.median()), ('Second highest country: same answer, %', by.nlargest(2).iloc[1])]
    M = {k: moments(g) for k, g in d.groupby('iso3') if k != 'IRQ'}; W = {'model priorities (health .42, freedom .293, money .34)': (.42, .293, .34), 'health only': (1, 0, 0), 'freedom only': (0, 1, 0), 'finances only': (0, 0, 1)}
    for name, b in W.items():
        k = []
        for iso, g in d[d.iso3 != 'IRQ'].groupby('iso3'):
            g = g.dropna(subset=ALL); m, s, C, n = M[iso]; v = g[X].to_numpy()/(1 if name.startswith('model') else s[:3]); z = (g[X].to_numpy()-m[:3])/s[:3]; y, w = g[Y].to_numpy(), g.w.to_numpy()
            k.append(r2(v@np.array(b, float), y, w)/r2(z@weights(C), y, w))   # own weights fitted on the same people, so slightly generous to them
        k = np.array(k); out += [(f'{name}: typical share of own-weights accuracy kept', np.median(k)), (f'{name}: countries keeping 90%, %', 100*(k >= .9).mean())]
    e = pd.read_csv(HERE/'equation.csv').set_index('iso3'); o = e.drop('IRQ'); out += [('Without Iraq, shared weights: countries keeping 90%, %', 100*(o.shared_kept >= .9).mean()), ('Without Iraq, typical accuracy (squared correlation)', o.own.median())]
    b = weights(np.mean([m[2] for m in M.values()], 0)); out += [(f'Shared weight, {n}, % of total', 100*v) for n, v in zip(X, b/b.sum())]
    r = pd.DataFrame(out, columns=['check', 'value']); r.to_csv(HERE/'extra.csv', index=False, float_format='%.3f'); print(r.round(3).to_string(index=False))
