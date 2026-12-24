"""Supplementary synthetic checks. Run after publication_verify.py restores V5."""
from pathlib import Path
import argparse, hashlib, json, sqlite3
import numpy as np
import pandas as pd
import networkx as nx
from scipy.stats import t

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def goals(weights, overhead):
    """Compare equal splits to the optimum across all active support sizes."""
    w = np.sort(weights, axis=1)[:, ::-1]
    equal, free = [], []
    for k in range(1, w.shape[1] + 1):
        top = w[:, :k]
        budget = 1 - k * overhead
        equal.append(top.sum(1) * -np.expm1(-max(budget/k, 0)))
        # Equal marginal utility for every active goal. Nonpositive allocations
        # represent smaller supports already evaluated at their own fixed costs.
        logw = np.log(top)
        x = logw - logw.mean(1, keepdims=True) + budget/k
        value = (top * -np.expm1(-x)).sum(1)
        free.append(np.where((x > 0).all(1), value, -np.inf))
    a, b = np.array(equal), np.array(free)
    if (b.max(0) < a.max(0) - 1e-12).any():
        raise ValueError("Equal allocation must be feasible in the expanded search")
    ke, kf = a.argmax(0)+1, b.argmax(0)+1
    return dict(overhead=overhead, equal_median=np.median(ke), free_median=np.median(kf),
                changed=int((ke != kf).sum()), mean_improvement=(b.max(0)-a.max(0)).mean())


def ranking(people, links):
    graph = nx.from_pandas_edgelist(links, 'person_a', 'person_b')
    graph.add_nodes_from(people.index)
    full = pd.Series(nx.betweenness_centrality(graph))
    sample = pd.Series(nx.betweenness_centrality(graph, k=100, seed=42))
    return dict(exact_id=full.idxmax(), exact_max=full.max(), sampled_id=sample.idxmax(),
                sampled_max=sample.max(), overlap=len(set(full.nlargest(10).index) &
                set(sample.nlargest(10).index)), spearman=sample.corr(full, method='spearman'))


def ties(s):
    result = {}
    for name, fn in [('arithmetic', lambda x:x.mean(1)),
                     ('geometric', lambda x:np.exp(np.log(x.clip(min=1e-6)).mean(1))),
                     ('maximum', lambda x:x.max(1))]:
        gains = []
        for j in range(s.shape[1]):
            a = s.copy()
            a[:, j] = np.minimum(1, a[:, j]+.05)
            gains.append(fn(a)-fn(s))
        g = np.stack(gains, axis=1)
        top = g.max(1)
        best = np.isclose(g, top[:, None], atol=1e-8, rtol=1e-5)
        weak = best[np.arange(len(s)), s.argmin(1)]
        tied = best.sum(1) > 1
        zero = np.isclose(top, 0, atol=1e-8)
        result[name] = dict(unique=int((weak & ~tied).sum()),
                            positive_tie=int((weak & tied & ~zero).sum()),
                            zero_tie=int((weak & tied & zero).sum()), other=int((~weak).sum()))
    return result


def interval(values):
    # Unit of repetition is one independent random stream, conditional on inputs.
    v = np.asarray(values)
    se = v.std(ddof=1)/np.sqrt(len(v))
    half = t.ppf(.975, len(v)-1)*se
    return dict(mean=v.mean(), mcse=se, low=v.mean()-half, high=v.mean()+half,
                positive=int((v>0).sum()), negative=int((v<0).sum()), n=len(v))


def demand(s):
    # Each scenario shares all eight shocks with probability rho. Otherwise
    # they are independent. Marginals stay U(.1,1), pair correlation = rho.
    rows = []
    for seed in range(6001,6041):
        r = np.random.default_rng(seed)
        common = r.uniform(.1,1,(400,1))
        separate = r.uniform(.1,1,(400,s.shape[1]))
        u = r.random((400,1))
        for rho in [0,.25,.5,.75,1]:
            shocks = np.where(u < rho, common, separate)
            focused = shocks[:,s.argmax(1)]*s.max(1)
            spread = shocks @ s.T / s.shape[1]
            rows.append([seed,rho,np.quantile(focused,.1,axis=0).mean(),
                         np.quantile(spread,.1,axis=0).mean()])
    d = pd.DataFrame(rows,columns=['seed','rho','specialist','diversified'])
    results = {str(key):interval(g.diversified-g.specialist) for key,g in d.groupby('rho')}
    results['common_exact'] = dict(specialist=.19*s.max(1).mean(), diversified=.19*s.mean())
    return d, results


def bandit(p):
    truth = .3 + .4*p[['learning','digital']].values
    n = len(p)
    rows = []
    for seed in range(5001,5101):
        rng = np.random.default_rng(seed)
        draws = rng.random((120,n,2))
        explore = rng.random((120,n))
        choices = rng.integers(0,2,(120,n))
        rewards = []
        for eps in (0,.1,.3):
            count = np.ones((n,2))
            total = .5*count
            idx = np.arange(n)
            wins = 0
            for j in range(120):
                act = np.where(explore[j]<eps,choices[j],(total/count).argmax(1))
                success = draws[j,idx,act] < truth[idx,act]
                count[idx,act] += 1
                total[idx,act] += success
                wins += success.sum()
            rewards.append(wins/(120*n))
        rows.append([seed,*rewards])
    d = pd.DataFrame(rows,columns=['seed','greedy','eps_10','eps_30'])
    return d, {k:interval(100*(d[k]-d.greedy)) for k in ('eps_10','eps_30')}


def fee_study():
    src = ROOT/'science-integrated/run.py'
    if hashlib.sha256(src.read_bytes()).hexdigest() != '270f4571ef9cc54964720ef91a4e9fac75c1f99a3bee0ba39fc4de90d601b3b6':
        raise ValueError('Review integrated engine before replaying')
    code = src.read_text().split("cols=['seed'")[0]
    for old,new in [('for seed in [2034,2035,2036]:','for seed in range(2034,2137):'),
                    ('for eff in [.7,1,1.3]:','for eff in [1.0]:'),
                    ('for policy in range(5):','for policy in [0,4]:'),
                    ('fees=T.fee.values.reshape(n,4,4)','fees=4*T.fee.values.reshape(n,4,4)')]:
        if code.count(old)!=1:
            raise ValueError(old)
        code = code.replace(old,new)
    ns = {'__file__':str(src)}
    exec(compile(code,'matched_fees','exec'),ns)
    if any(time>1e-8 or cash>1e-8 or violations for _,_,_,time,cash,violations in ns['checks']):
        raise ValueError('Accounting or privacy violation')
    w = pd.DataFrame(ns['ends'],columns=['seed','efficiency','policy','person','u']).pivot(
        index=['seed','person'],columns='policy',values='u')
    if w.shape!=(103000,2) or w.isna().any().any():
        raise ValueError('Incomplete paired data')
    d = (w.Adaptive-w['Human-led'])*100
    runs = d.groupby(level='seed').agg(mean='mean',share=lambda x:(x>0).mean(),
        wins=lambda x:(x>0).sum(),losses=lambda x:(x<0).sum(),
        avg_win=lambda x:x[x>0].mean(),avg_loss=lambda x:x[x<0].mean())
    new = runs.loc[2037:]
    return runs.reset_index(), dict(reference_seeds_gap=runs.iloc[:3]['mean'].mean(),
        original_wins=int(runs.iloc[:3].wins.sum()), fresh_gap=interval(new['mean']),
        fresh_share=interval(new.share), majority=int((new.share>.5).sum()))


def supporting(p, v, s):
    b = v.pivot(index='person_id',columns='dimension',values='baseline')
    w = v.pivot(index='person_id',columns='dimension',values='weight')
    g = w*np.minimum(.1,1-b)
    equal = (w*np.minimum(.1/7,1-b)).sum(1)
    a, c, base = .2*p.learning,.2*p.digital,p.support
    top = b.mean(1)>=b.mean(1).quantile(.75)
    score = (b*w).sum(1)
    r = p.resources
    graph = nx.from_pandas_edgelist(pd.read_csv(ROOT/'science-v4/relationships.csv'),'person_a','person_b')
    donor = r>.7
    recv = pd.Series(0.,index=r.index)
    for i in r.index[donor]:
        recv.loc[list(graph.neighbors(i))] += .05/graph.degree(i)
    delta = np.sqrt(r-.05*donor+recv)-np.sqrt(r)
    day28 = []
    for schedule in [[5]*28,([0]*6+[35])*4]:
        skill = p.learning.copy()
        for minutes in schedule:
            skill = (1-(1-skill)*np.exp(-.003*minutes))*.999
        day28.append(skill.mean()*100)
    return {'8':dict(ratio_of_means=g.max(1).mean()/equal.mean(),mean_of_ratios=(g.max(1)/equal).mean()),
        '11':dict(day28_gap=day28[0]-day28[1]),
        '21':dict(uncapped=(.5*a*c).mean(),cells=[x.clip(upper=1).mean() for x in (base,base+a,base+c,base+a+c+.5*a*c)]),
        '46':dict(no_noise_fraction=(score[top]<score.median()).mean()),
        '48':dict(donors=int(donor.sum()),sent=.05*donor.sum(),received=recv.sum(),
                  donor_change=delta[donor].sum(),other_change=delta[~donor].sum())}


def main(out):
    out.mkdir(parents=True,exist_ok=True)
    db = ROOT/'science-v5/extensions.sqlite'
    if hashlib.sha256(db.read_bytes()).hexdigest()!='202b39ffce74cee203431121ead8f41197e7c30ac2ee6a48c5254d9951412854':
        raise ValueError('Restore the original V5 with publication_verify.py')
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        v = pd.read_sql('select * from personal_value',con)
        s = pd.read_sql('select * from skill',con).pivot(index='person_id',columns='skill',values='baseline').values
    p = pd.read_csv(ROOT/'science-v4/people.csv').set_index('person_id')
    w = v.pivot(index='person_id',columns='dimension',values='weight').values
    result = supporting(p,v,s)
    result['6'] = [goals(w,h) for h in [0,.02,.08,.15,.25]]
    result['17'] = ranking(p,pd.read_csv(ROOT/'science-v4/relationships.csv'))
    result['30'] = ties(s)
    for key,fn,args in [('36',demand,(s,)),('40',bandit,(p,)),('52',fee_study,())]:
        runs,result[key] = fn(*args)
        runs.to_csv(out/f'seeds-{key}.csv',index=False,float_format='%.12g')
        print('Computed',key,flush=True)
    (out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE)
    main(parser.parse_args().output)
