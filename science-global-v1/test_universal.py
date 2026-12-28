"""Can country facts predict a country's average wellbeing? Follows TEST-PLAN.md. Writes test_results.csv and brazil_test.csv."""
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
D = pd.read_csv(HERE/'sources/wellbeing_means.csv').set_index('iso3')
DIMS = dict(health='health_mean', money='money_mean', meaning='meaning_mean', connection='connection_mean', contribution='volunteer_share')
BUILD = ['PHL', 'IDN', 'USA', 'KEN']; HELD = 'BRA'; GRID = (0., .1, .3, 1., 3., 10., 30.)
X = np.c_[np.log(D.gdp_ppp_2023), D.life_expectancy_2023]

def fit(x, y, x0, lam):
    m, s = x.mean(0), x.std(0); z = (x-m)/s; b = np.linalg.solve(z.T@z+(lam+1e-9)*np.eye(z.shape[1]), z.T@(y-y.mean())); return y.mean()+(x0-m)/s@b
def model_c(x, y, x0):
    """Choose shrinkage by leaving one out inside the training countries."""
    n = len(y); err = [np.mean([abs(y[i]-fit(np.delete(x, i, 0), np.delete(y, i), x[i], l)) for i in range(n)]) for l in GRID]; return fit(x, y, x0, GRID[int(np.argmin(err))])
def predict(x, y, x0): return dict(A=y.mean(), B=fit(x[:, :1], y, x0[:1], 0.), C=model_c(x, y, x0))

def leave_one_out():
    out = []
    for d, c in DIMS.items():
        y = D[c].to_numpy(); P = pd.DataFrame([predict(np.delete(X, i, 0), np.delete(y, i), X[i]) for i in range(len(y))]); e = P.sub(y, axis=0).abs(); mae = e.mean()
        for m in 'BC':
            gain, wins = 100*(1-mae[m]/mae.A), 100*(e[m] < e.A).mean()
            out.append(dict(dimension=d, model=m, countries=len(y), baseline_error=mae.A, model_error=mae[m], error_cut_pct=gain, wins_pct=wins, passes=bool(gain >= 20 and wins >= 60)))
    return pd.DataFrame(out)
def held_back():
    i = [D.index.get_loc(k) for k in BUILD]; h = D.index.get_loc(HELD); out = []
    for d, c in DIMS.items():
        y = D[c].to_numpy(); p = predict(X[i], y[i], X[h]); out.append(dict(dimension=d, published=y[h], **{f'predicted_{k}': v for k, v in p.items()}, **{f'error_{k}': abs(v-y[h]) for k, v in p.items()}, typical_country_gap=np.abs(y-y.mean()).mean()))
    return pd.DataFrame(out)
if __name__ == '__main__':
    a, b = leave_one_out(), held_back(); a.to_csv(HERE/'test_results.csv', index=False, float_format='%.4f'); b.to_csv(HERE/'brazil_test.csv', index=False, float_format='%.4f')
    print(a.round(3).to_string(index=False)); print(b.round(2).to_string(index=False))
