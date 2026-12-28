"""Build fictional adults for five countries from published statistics. Every person is invented.
Usage: python science-global-v1/build.py [people per country=2000]   Writes people.csv, checks.csv and links_check.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import beta, norm, rankdata
from test_universal import D, HELD, held_back, leave_one_out
HERE = Path(__file__).resolve().parent; S = HERE/'sources'
FACTS = pd.read_csv(S/'country_facts.csv').set_index('iso3').join(pd.read_csv(S/'institution_facts.csv').set_index('iso3')); POP = pd.read_csv(S/'population_by_age_2023.csv'); AGE = pd.read_csv(S/'age_profiles.csv')
# Assumptions, not taken from a source for these countries
SD_UNPUBLISHED = 2.1        # spread of meaning and connection; published values for connection run from 1.65 to 2.76
SD_CONNECTION = dict(IDN=1.65)
INCOME_MONEY = .25          # link between income rank and financial security
INCOME_NET, AGE_NET = .4, -.4   # links between income rank or age and being online
HOURS_SD = 14.
ITEMS = 'H LS MH PH SP W PG GU C SR E WS'.split()
USE = dict(health=['PH'], money=['E'], meaning=['SP', 'W'], connection=['C', 'SR'], contribution=['PG'])

def links():
    """Correlations between dimensions, recovered from the study's published partial correlations."""
    P = np.eye(12)
    for r in pd.read_csv(S/'links.csv').itertuples(): i, j = ITEMS.index(r.a), ITEMS.index(r.b); P[i, j] = P[j, i] = -r.partial
    V = np.linalg.inv(P); V /= np.sqrt(np.outer(V.diagonal(), V.diagonal())); L = np.array([[float(i in v)/len(v) for i in ITEMS] for v in USE.values()])
    C = L@V@L.T; return C/np.sqrt(np.outer(C.diagonal(), C.diagonal()))
def score(latent, mean, sd):
    """0-10 scores whose average and spread match the published ones, keeping people's order."""
    m, v = mean/10, (sd/10)**2; k = m*(1-m)/v-1; return 10*beta.ppf((rankdata(latent)-.5)/len(latent), m*k, (1-m)*k)
def tilt(age, col):
    """Published average age pattern across 22 countries, in points."""
    mid = np.r_[21., 27, 35, 45, 55, 65, 75, 85]; y = AGE[col].to_numpy(); return np.interp(age, mid, y)
SHAPE = lambda a: np.interp(a, [15, 20, 27, 45, 55, 62, 70, 80, 100], [.15, .6, 1, 1.05, .95, .65, .3, .1, .02])
def bisect(f, goal, lo=0., hi=6.):
    for _ in range(60): m = (lo+hi)/2; lo, hi = (m, hi) if f(m) < goal else (lo, m)
    return (lo+hi)/2
def employed_prob(age, rate, w, p, youth):
    """Assumed age shape, scaled to two published rates: ages 15 to 24 (both sexes), then everyone 15 and over for that sex."""
    a = np.arange(15, 101); y = a < 25; wy = (p.popM+p.popF).to_numpy()[y]
    ky = bisect(lambda k: (np.minimum(SHAPE(a[y])*k, .97)*wy).sum()/wy.sum(), youth); young = (np.minimum(SHAPE(a[y])*ky, .97)*w[y]).sum()
    k = bisect(lambda k: (young+(np.minimum(SHAPE(a[~y])*k, .97)*w[~y]).sum())/w.sum(), rate); return np.minimum(SHAPE(age)*np.where(age < 25, ky, k), .97)
def income_curve(f):
    """Income by rank: a lognormal start, bent until seven groups hold the income shares the World Bank publishes."""
    g = (np.arange(200_000)+.5)/200_000; edge = np.array([0, .1, .2, .4, .6, .8, .9, 1.]); want = np.array([f.share_low10, f.share_low20-f.share_low10, f.share_2nd, f.share_3rd, f.share_4th, f.share_top20-f.share_top10, f.share_top10]); want = want/want.sum()
    knots = norm.ppf((edge[:-1]+edge[1:])/2); z = norm.ppf(g); sd = np.sqrt(2)*norm.ppf((f.gini/100+1)/2); adj = np.zeros(7); part = np.minimum(np.searchsorted(edge, g, side='right')-1, 6)
    line = lambda x, y: np.where(x < knots[0], y[0]+(x-knots[0])*(y[1]-y[0])/(knots[1]-knots[0]), np.where(x > knots[-1], y[-1]+(x-knots[-1])*(y[-1]-y[-2])/(knots[-1]-knots[-2]), np.interp(x, knots, y)))
    for _ in range(400): q = np.exp(sd*z+line(z, adj)); have = np.bincount(part, q, 7)/q.sum(); adj += .5*np.log(want/have)
    assert np.abs(have-want).max() < 5e-4 and (np.diff(q) > 0).all(); q *= f.income_day_ppp/q.mean(); return lambda u: np.interp(u, g, q)

def country(iso, n, seed, target):
    r = np.random.default_rng([2026, seed]); f = FACTS.loc[iso]; p = POP[POP.iso3 == iso]; ad = p[p.age >= 18]
    male = r.random(n) < ad.popM.sum()/(ad.popM.sum()+ad.popF.sum()); age = np.where(male, r.choice(ad.age, n, p=ad.popM/ad.popM.sum()), r.choice(ad.age, n, p=ad.popF/ad.popF.sum()))
    emp = r.random(n) < np.where(male, employed_prob(age, f.emp_male/100, p.popM.to_numpy(), p, f.emp_15_24/100), employed_prob(age, f.emp_female/100, p.popF.to_numpy(), p, f.emp_15_24/100))
    hours = np.where(emp, np.clip(np.where(male, f.hours_male, f.hours_female)+HOURS_SD*r.normal(size=n), 1, 98), 0)
    zi = r.normal(size=n); income = income_curve(f)((rankdata(zi)-.5)/n)
    za = (age-age.mean())/age.std(); net = INCOME_NET*zi+AGE_NET*za+r.normal(size=n); online = rankdata(-net) <= round(n*f.internet/100)
    z = dict(zip(USE, (np.linalg.cholesky(links())@r.normal(size=(5, n)))))
    z['money'] = np.sqrt(1-INCOME_MONEY**2)*z['money']+INCOME_MONEY*zi
    z['health'] = z['health']+tilt(age, 'health')/target['health'][1]; z['money'] = z['money']+tilt(age, 'money')/target['money'][1]
    z['connection'] = z['connection']+np.interp(age, [21, 85], [7.37, 7.90])/target['connection'][1]
    d = pd.DataFrame(dict(person_id=[f'{iso}{i:05d}' for i in range(n)], country=iso, role=f.role, age=age, sex=np.where(male, 'male', 'female'), employed=emp.astype(int), weekly_hours=hours.round(1), income_day_ppp=income.round(2), online=online.astype(int)))
    for k in ('health', 'money', 'meaning', 'connection'): d[k] = score(z[k], *target[k]).round(2)
    d['volunteers'] = (rankdata(-z['contribution']) <= round(n*target['contribution'])).astype(int); return d

def targets():
    """Published averages for build countries. Brazil uses only what the test plan allows: a prediction from the other four."""
    t = {i: dict(health=(m.health_mean, m.health_sd), money=(m.money_mean, m.money_sd), meaning=(m.meaning_mean, SD_UNPUBLISHED), connection=(m.connection_mean, SD_CONNECTION.get(i, SD_UNPUBLISHED)), contribution=m.volunteer_share) for i, m in D.loc[[i for i in FACTS.index if i != HELD]].iterrows()}
    passed = {d: g.sort_values('error_cut_pct').iloc[-1].model for d, g in leave_one_out().query('passes').groupby('dimension')}; b = held_back().set_index('dimension'); h = {k: float(b.loc[k, 'predicted_'+passed.get(k, 'A')]) for k in USE}
    sd = lambda k: float(np.mean([v[k][1] for v in t.values()])); t[HELD] = {k: (h[k], sd(k)) if k != 'contribution' else h[k] for k in USE}; return t

def main(n):
    t = targets(); P = pd.concat([country(i, n, s, t[i]) for s, i in enumerate(FACTS.index)], ignore_index=True); P.to_csv(HERE/'people.csv', index=False); out = []
    # Poverty rates were not used in the build, but they come from the same surveys as the income shares
    pov = dict(PHL=(5.3, 58.7), IDN=(3.7, 64.1), USA=(1.1, 1.8), KEN=(45.5, 90.1), BRA=(3.0, 20.6))
    for i, g in P.groupby('country', sort=False):
        f, m = FACTS.loc[i], D.loc[i]; a = lambda check, built, source, used: out.append(dict(country=i, check=check, built=built, published=source, used_in_build=used))
        a('Below $3.00 a day, %', 100*(g.income_day_ppp < 3).mean(), pov[i][0], False); a('Below $8.30 a day, %', 100*(g.income_day_ppp < 8.3).mean(), pov[i][1], False)
        a('Average income a day, $', g.income_day_ppp.mean(), f.income_day_ppp, True); a('Online, %', 100*g.online.mean(), f.internet, True)
        for k in ('health', 'money', 'meaning', 'connection'): a(f'Average {k}', g[k].mean(), m[k+'_mean'], i != HELD)
        a('Volunteers, %', 100*g.volunteers.mean(), 100*m.volunteer_share, i != HELD)
    c = pd.DataFrame(out); c.to_csv(HERE/'checks.csv', index=False, float_format='%.2f'); L = pd.DataFrame(links(), USE, USE); L.to_csv(HERE/'links_check.csv', float_format='%.3f')
    print(c.round(2).to_string(index=False)); print(L.round(2).to_string()); print(P.groupby('country')[['health', 'money', 'meaning', 'connection']].corr().groupby(level=1).mean().round(2).to_string()); print(P.groupby('country')[['age', 'employed', 'weekly_hours']].mean().round(2).to_string())
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
