"""Priority weights drawn from published trade-off surveys, replacing weights that were equal on average.

Averages  Benjamin, Heffetz, Kimball and Szembrot (2014), Table 2, personal scenarios, 4,608 US respondents.
          Each coefficient is the pull of moving one aspect from its worst to its best rating, which is also what a weight
          means in U, where every dimension runs from 0 to 1. Aspects are matched to dimensions in priority_sources.csv.
          'close' aspects describe what the model measures; 'broad' adds related ones as a sensitivity test.
Spread    Benjamin and others (2025), NBER 33846: log preferences vary between people with exp(SD) of 1.84 to 2.59.
          The middle of that range on the log scale is used. Links between one person's priorities are not published, so none is assumed.
Which fictional person gets which priorities is still random. The studies find far more variation within demographic groups than between them.
"""
import sqlite3
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
DIMS = 'meaning money wellbeing connection growth freedom contribution'.split()
SPREAD = (np.log(1.84), (np.log(1.84)+np.log(2.59))/2, np.log(2.59))

def averages(which='close'):
    d = pd.read_csv(HERE/'priority_sources.csv'); d = d if which == 'broad' else d[d.set == 'close']
    m = d.groupby('dimension').coefficient.mean()[DIMS].to_numpy(); return m/m.sum()
def shift(mean, sd):
    """Log centers for which normalized weights average to the published shares. Fixed draw, so every cohort uses the same centers."""
    z = np.random.default_rng(0).normal(size=(100_000, 7))*sd; c = np.log(mean)
    for _ in range(60):
        w = np.exp(c+z); w /= w.sum(1)[:, None]; c += np.log(mean/w.mean(0))
    return c
def draw(n, seed, which='close', sd=SPREAD[1]):
    """n rows of seven weights that sum to one. sd=0 gives everyone the published average."""
    w = np.exp(shift(averages(which), sd)+np.random.default_rng([77, seed]).normal(size=(n, 7))*sd); return w/w.sum(1)[:, None]
def write(root, w):
    """Put weights where the frozen scripts read them: people.csv and the personal_value table."""
    f = Path(root)/'science-v4/people.csv'; p = pd.read_csv(f)
    p[['weight_'+d for d in DIMS]] = w; p.to_csv(f, index=False)
    with sqlite3.connect(Path(root)/'science-v5/extensions.sqlite') as c:
        c.executemany('update personal_value set weight=? where person_id=? and dimension=?', [(float(v), i, d) for i, row in zip(p.person_id, w) for d, v in zip(DIMS, row)])
if __name__ == '__main__':
    for s in ('close', 'broad'): print(s, dict(zip(DIMS, averages(s).round(3))))
    w = draw(10_000, 1); print('mean', w.mean(0).round(3), 'sd', w.std(0).round(3), 'top priority share', (np.bincount(w.argmax(1), minlength=7)/1e4).round(3))
