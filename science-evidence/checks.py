"""Independent checks on the 52 experiments: theory, chance, recalculation and changed assumptions.
Each check compares the published number with a value worked out here from the equation and frozen inputs."""
import math, sqlite3
from pathlib import Path
import networkx as nx, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
DIM = 'meaning money wellbeing connection growth freedom contribution'.split()

def run():
    p = pd.read_csv(ROOT/'science-v4/people.csv'); e = pd.read_csv(ROOT/'science-v4/relationships.csv'); n = len(p); out = []
    db = sqlite3.connect(ROOT/'science-v5/extensions.sqlite'); q = lambda s: pd.read_sql_query(s, db)
    W = p[['weight_'+d for d in DIM]].to_numpy(); L = p.learning.to_numpy()
    B = np.column_stack([p.purpose, np.clip(np.log1p(p.savings_months)/3, 0, 1), p.health, p.support, p.learning, p.autonomy, np.clip(p.hours_social/4, 0, 1)])
    H = np.minimum(.1, 1-B); G = W*H; rng = np.random.default_rng(20261224); shuffled = [W[rng.permutation(n)] for _ in range(200)]
    def add(week, kind, what, expected, published, tol, reading):
        out.append(dict(week=week, kind=kind, description=what, expected=round(float(expected), 5), published=float(published), tolerance=tol, agrees=int(abs(expected-published) <= tol), reading=reading))
    # recalculation = same equation, separate code; theory = known mathematics; correction = the published value needs replacing (none at present); chance = what random inputs give; assumption = result under a changed input
    add(1, 'recalculation', 'Spread of value at identical outcomes, points', 100*(W@B.mean(0)).std(ddof=1), 1.68, .01, 'Correct')
    c = np.cumsum([math.comb(120, j)*.025**j*.975**(120-j) for j in range(121)]); qf = lambda a: int(np.searchsorted(c, a))
    add(2, 'theory', 'Binomial P90 minus P10 losses x 0.7', .7*(qf(.9)-qf(.1)), 2.8, .1, 'Matches exact probability')
    add(3, 'recalculation', 'High to low health ratio, substitutable form', (lambda g, h: g[h >= np.quantile(h, .75)].mean()/g[h <= np.quantile(h, .25)].mean())(np.exp(-p.savings_months.to_numpy()/4)*(1-p.health.to_numpy()), p.health.to_numpy()), .22, .005, 'Correct')
    add(4, 'theory', 'Largest w squared over sum of w squared', (W.max(1)**2/(W**2).sum(1)).mean(), .453, .001, 'Exact formula; result is set by the weights')
    add(5, 'chance', 'Percent expected when weights are shuffled between people', 100*np.mean([((w*H).argmax(1) != B.argmin(1)).mean() for w in shuffled]), 84.1, 2, 'Close to chance, so not a finding about people')
    ws = np.sort(W, 1)[:, ::-1]; add(6, 'recalculation', 'Median best number of goals at 0.08 overhead', np.median(np.stack([ws[:, :k].sum(1)*(1-np.exp(-max(0, 1/k-.08))) for k in range(1, 8)], 1).argmax(1)+1), 2, 0, 'Correct')
    add(8, 'recalculation', 'Targeted over equal gain', G.max(1).mean()/(W*np.minimum(.1/7, 1-B)).sum(1).mean(), 2.1075, .0001, 'Correct; linear scores always favor focus')
    t = p[['hours_learn', 'hours_social', 'hours_leisure']].sum(axis=1); add(9, 'recalculation', 'P90 minus P10 hours', t.quantile(.9)-t.quantile(.1), 2.91, .01, 'Correct')
    def practice(plan, d):
        s = L.copy()
        for m in [*plan, *[0]*14]: s = (s+(1-s)*(1-np.exp(-.003*m)))*(1-d)
        return 100*s.mean()
    add(11, 'recalculation', 'Weekly minus daily practice at day 42, points', practice([0, 0, 0, 0, 0, 0, 35]*4, .001)-practice([5]*28, .001), .098, .005, 'Correct, but the gap is only 0.1 points')
    T = q('select * from task').merge(p[['person_id', 'privacy']], on='person_id'); T = T.merge(T[T['mode'] == 0][['person_id', 'activity', 'duration']].rename(columns={'duration': 'h'}), on=['person_id', 'activity'])
    scale = float(pd.read_csv(ROOT/'science-integrated-v2/results.csv').query("population=='Original 1,000' and version=='all fixes (v2)'").savings_scale.iloc[0])
    def tasks(k):
        x = T.assign(gross=(T.h-T.duration)*k); x['net'] = x.gross-x.setup/20-x.verification; z = x[x['mode'] == 2]; a = x[x['mode'] > 0]; i = ['person_id', 'activity']
        return {13: 100*(a.net <= 0).mean(), 26: 100*((z.net > 0) & (z.gross-3*(z.verification+z.setup/20) < 0)).mean(), 45: 100*(z.net-2*z.privacy*.3 > 0).mean(),
                50: (x.groupby(i).net.max()-x[x.privacy_cost <= .1].groupby(i).net.max()).groupby(level=0).sum().mean(), 51: 100*(x.loc[x.groupby(i).net.idxmax()].groupby('person_id')['mode'].nunique() > 1).mean()}
    pub = {13: 15.2, 26: 39.5, 45: 34.5, 50: .364, 51: 23.5}; now, low = tasks(1), tasks(scale)
    for w, v in pub.items():
        add(w, 'recalculation', 'Original AI time savings', now[w], v, .06 if w != 50 else .001, 'Correct for the original assumption')
        add(w, 'assumption', 'Survey-based AI time savings (EV01)', low[w], v, 2 if w != 50 else .02, 'Changes a lot: depends on an assumption the evidence contradicts')
    a, b = W[:, 4]*L, W[:, 2]*p.health.to_numpy(); add(15, 'theory', 'Median of a squared over a squared plus b squared, percent', 100*np.median(a**2/(a**2+b**2)), 26, .6, 'Matches the exact solution')
    g = pd.qcut(p.resources, 4); add(16, 'recalculation', 'Between-group share, percent', 100*p.digital.groupby(g, observed=True).transform('mean').var()/p.digital.var(), 9.2, .05, 'Correct; describes how the data was built')
    deg = 2*len(e)/n; peak = max(nx.betweenness_centrality(nx.from_pandas_edgelist(e, 'person_a', 'person_b')).values())
    add(17, 'recalculation', 'Exact highest betweenness', peak, .00653, .00001, 'Correct')
    for prob, v in [(.03, 17), (.1, 574.5)]:
        lam = deg*prob; s = 0. if lam < 1 else 1.
        for _ in range(500): s = 1-math.exp(-lam*s)
        add(18, 'theory', f'Random network reach at p = {prob}', 10/(1-lam) if lam < 1 else n*s, v, 2 if lam < 1 else 25, 'Close to random-network theory')
    lam = deg*.9; s = 1.
    for _ in range(100): s = 1-math.exp(-lam*s)
    add(22, 'theory', f'Connected share of a random network with {lam:.1f} links each after removal', s, 1., .001, 'Close to guaranteed at this many links')
    A_, B_ = .2*L, .2*p.digital.to_numpy(); cl = lambda x: np.clip(x, 0, 1); b_ = p.support.to_numpy()
    add(21, 'recalculation', 'Average interaction', (cl(b_+A_+B_+.5*A_*B_)-cl(b_+A_)-cl(b_+B_)+b_).mean(), -.0012, .0001, 'Correct')
    F = p[['age', 'resources', 'learning', 'digital', 'health', 'support', 'autonomy', 'purpose', 'care', 'income', 'savings_months', 'privacy', 'language_barrier', 'access']]; d = np.sqrt((((F-F.mean())/F.std(ddof=0))**2).mean(axis=1))
    add(23, 'recalculation', 'Median distance', d.median(), .96, .005, 'Correct'); add(23, 'recalculation', 'Nearest person', d.min(), .44, .005, 'Correct')
    D = q('select * from decision'); add(24, 'recalculation', 'Confidence minus accuracy, percent', 100*(np.maximum(D.forecast, 1-D.forecast)-((D.forecast >= .5) == D.outcome)).mean(), 6.96, .01, 'Correct')
    base = .08+.2*L; add(27, 'theory', 'Months saved, effect +0.15, from 1/p', (1/base-1/(base+.15)).mean(), 3.22, .01, 'Exact formula')
    add(28, 'recalculation', 'Percent changing top priority when one set of factors is applied to all ages', 100*(W.argmax(1) != (W*[1.2, .8, 1.5, 1.2, .6, 1, 1.1]).argmax(1)).mean(), 29.2, .05, 'Number is right, but age is never used')
    S = q('select * from skill').pivot(index='person_id', columns='skill', values='baseline').loc[p.person_id].to_numpy()
    wk = S.argmin(1); add(30, 'theory', 'Percent of cases where the weakest skill ties for best under a plain average', 100*np.mean(np.minimum(1, S[np.arange(n), wk]+.05)-S[np.arange(n), wk] >= .05-1e-9), 100, 0, 'True by definition: a mean treats every skill alike')
    end = lambda a, f: ((1-(1-L)*(1-a)**12)*(1-f)**12).mean(); add(31, 'theory', 'Slow learner ahead after 12 idle periods (1 = yes)', float(end(.06, .02) > end(.12, .06)), 1, 0, 'Exact formula')
    add(33, 'recalculation', 'Price ratio', (S > .6).sum()/(np.clip(S+.15, 0, 1) > .6).sum(), .545, .001, 'Correct; the rule sets the result')
    add(34, 'chance', 'Percent expected if the two skills were unrelated', 50, 71.2, 3, 'Above 50% because both skills are built from the same learning score')
    ix = {v: i for i, v in enumerate(p.person_id)}; N = [[] for _ in range(n)]
    for a0, b0 in zip(e.person_a, e.person_b): N[ix[a0]].append(ix[b0]); N[ix[b0]].append(ix[a0])
    res = p.resources.to_numpy(); don = res > .7; rec = np.zeros(n)
    for i0 in np.flatnonzero(don): rec[N[i0]] += .05/len(N[i0])
    add(48, 'recalculation', 'Net change in total utility', (np.sqrt(res+rec-.05*don)-np.sqrt(res)).sum(), 6.72, .005, 'Correct; donors lose and others gain')
    names = sorted(q('select distinct skill from skill').skill); req = pd.DataFrame({'analyst': {'analysis': .8, 'digital': .7, 'communication': .5}, 'caregiver': {'care': .8, 'communication': .7, 'practical': .6}, 'designer': {'creative': .8, 'digital': .6, 'communication': .5}, 'coordinator': {'planning': .8, 'communication': .7, 'digital': .5}}).T.reindex(columns=names).fillna(.3).to_numpy()
    add(35, 'recalculation', 'Percent within a 0.2 average gap', 100*(np.maximum(req[None]-S[:, None], 0).mean(2).min(1) <= .2).mean(), 82.1, .05, 'Correct')
    add(36, 'recalculation', 'Diversified cutoff with one shared shock', .19*S.mean(1).mean(), .082, .0005, 'Correct'); add(36, 'recalculation', 'Specialist cutoff with one shared shock', .19*S.max(1).mean(), .126, .0005, 'Correct; the ranking depends on how shocks are linked')
    a_ = B.mean(1); u_ = (W*B).sum(1); add(46, 'recalculation', 'Percent of top achievers below median without noise', 100*(u_[a_ >= np.quantile(a_, .75)] < np.median(u_)).mean(), 2.4, .05, 'Correct; most of the 21.2% is the noise we added')
    add(37, 'theory', 'Mean of the loss distribution we chose', math.exp(3.2+.32), 33.88, .3, 'The result is the input')
    te = q('select outcome from decision').outcome.mean(); add(38, 'theory', 'Brier score of a constant forecast, q(1 - q)', te*(1-te), .25, .002, 'Benchmark matches theory')
    pr = D.prior.clip(.0001, .9999); po = 1/(1+np.exp(-(np.log(pr/(1-pr))+D.evidence))); add(39, 'recalculation', 'Average belief change, points', 100*(po-pr).abs().mean(), 21.5, .05, 'Correct')
    arm = np.stack([.3+.4*L, .3+.4*p.digital.to_numpy()], 1)
    add(40, 'chance', 'Reward from choosing at random', arm.mean(), .4771, .005, f'Better than random, but well short of always picking the best option ({arm.max(1).mean():.3f})')
    add(41, 'theory', 'Skip 5 of 12 rule, percent', 100*5/12*sum(1/(i-1) for i in range(6, 13)), 40.3, 5.7, 'Within sampling error of the classic result (300 people)')
    x = np.exp(3+.7*rng.standard_normal(2_000_000)); u = rng.uniform(0, 20, 2_000_000); add(42, 'theory', 'Expected loss avoided under the chosen distributions', np.maximum(u-x, 0).mean(), .963, .05, 'The result follows from the distributions we chose')
    V = (x-u)[:1_999_998].reshape(-1, 3); add(44, 'theory', 'Best of three offers less cost under the chosen distributions', V.max(1).mean()-1.5, 31.78, 1.5, 'The result follows from the distributions we chose')
    add(47, 'recalculation', 'Points lost by targeting money', 100*(G.max(1)-G[:, 1]).mean(), 1.59, .005, 'Correct')
    best = (H*W.mean(0)).argmax(1); add(49, 'chance', 'Percent expected when weights are shuffled between people', 100*np.mean([((w*H).argmax(1) != best).mean() for w in shuffled]), 82.9, 2, 'Close to chance for these weights')
    v2 = pd.read_csv(ROOT/'science-evidence/data/scenario.csv').query("population=='Original 1,000'").set_index('scenario').Adaptive
    add(52, 'assumption', 'Adaptive gain at normal fees after fixes and privacy cost, points', v2['reference (v2 + privacy)'], .958, .2, 'The original gain does not survive the fixes')
    add(52, 'assumption', 'Adaptive gain at four times the fee in v2, points', v2['v2 without privacy, four times the fee'], -.0122, .1, 'The deficit is far larger in v2, and the majority shrinks to 51%')
    add(52, 'assumption', 'Normal fees, if saved work time goes back to work (EV02, EV03)', v2['all saved work time goes back to work'], .958, .2, 'Turns clearly negative')
    db.close(); return pd.DataFrame(out)
if __name__ == '__main__': print(run().to_string())
