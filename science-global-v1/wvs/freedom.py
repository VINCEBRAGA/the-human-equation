"""Give the fictional people a freedom score from World Values Survey country results. Kept in its own file because the survey allows non-profit use only.
Uses each country's average, spread, and link of freedom with health and finances. Any link with meaning, connection or volunteering is unknown and left out.
Brazil stays held back: it gets the average of the four build countries. Usage: python science-global-v1/wvs/freedom.py"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm, rankdata
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import build as B
def make():
    P = pd.read_csv(HERE.parent/'people.csv'); S = pd.read_csv(HERE/'country_summary.csv').set_index('iso3'); four = S.loc[[i for i in B.FACTS.index if i != B.HELD]].mean(numeric_only=True); out = []
    for n, (iso, g) in enumerate(P.groupby('country', sort=False)):
        s = four if iso == B.HELD else S.loc[iso]; z = np.c_[[norm.ppf((rankdata(g[c])-.5)/len(g)) for c in ('health', 'money')]]; R = np.corrcoef(z); r = np.array([s.r_health_freedom, s.r_freedom_finances]); b = np.linalg.solve(R, r)
        f = b@z+np.sqrt(1-r@b)*np.random.default_rng([48, n]).normal(size=len(g)); out.append(pd.DataFrame(dict(person_id=g.person_id, freedom=B.score(f, s.freedom_mean, s.freedom_sd).round(2))))
    return pd.concat(out, ignore_index=True)
if __name__ == '__main__':
    f = make(); f.to_csv(HERE/'freedom.csv', index=False); j = pd.read_csv(HERE.parent/'people.csv').merge(f); print(j.groupby('country').freedom.agg(['mean', 'std']).round(2)); print(j.groupby('country')[['health', 'money', 'freedom']].corr().xs('freedom', level=1).round(2))
