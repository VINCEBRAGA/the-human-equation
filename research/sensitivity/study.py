"""Sensitivity analyses of experiments 6, 30, 36 and 40 on frozen synthetic inputs."""
import argparse
import hashlib
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import t

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def inputs():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, path = line.split('  ')
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed input '+path)
    db = ROOT/'science-v5/extensions.sqlite'
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        v = pd.read_sql('select * from personal_value',c)
        s = pd.read_sql('select * from skill',c).pivot(index='person_id',columns='skill',values='baseline')
    c.close()
    return (v.pivot(index='person_id',columns='dimension',values='weight').values,
            s.values,pd.read_csv(ROOT/'science-v4/people.csv'))


def goals(w, budget, curve):
    w = -np.sort(-w,axis=1)
    equal, free = [], []
    for k in range(1,w.shape[1]+1):
        a = w[:,:k]
        b = budget-.08*k
        if b<=0:
            break
        if curve=='exponential':
            f = lambda z: -np.expm1(-z)
            x = np.log(a)-np.log(a).mean(axis=1,keepdims=True)+b/k
        else:
            f = np.log1p
            x = a*(b+k)/a.sum(axis=1,keepdims=True)-1
        np.testing.assert_allclose(x.sum(axis=1), b, atol=1e-12)
        equal.append(a.sum(axis=1)*f(b/k))
        free.append(np.where((x>0).all(axis=1),(a*f(x)).sum(axis=1),-np.inf))
    equal, free = np.array(equal),np.array(free)
    if np.any(free.max(0)<equal.max(0)-1e-12):
        raise ValueError('Infeasible optimum')
    e,u = equal.argmax(0)+1,free.argmax(0)+1
    return dict(curve=curve,budget=budget,equal_median=np.median(e),free_median=np.median(u),
                fewer=(u<e).sum(),more=(u>e).sum(),changed=(u!=e).sum(),
                mean_gain=np.maximum(0,free.max(0)-equal.max(0)).mean())


def skills(s,weighted,unequal,selected):
    # Rotate the favored skill through every column to avoid choosing one after seeing results.
    w = np.ones(8)
    inc = np.full(8,.05)
    if weighted:
        w[selected] = 2
    if unequal:
        inc[selected] = .10
    w /= w.sum()
    value = lambda x: np.exp(np.log(x.clip(min=1e-6))@w)
    gains = []
    for j in range(8):
        a = s.copy()
        a[:,j] = np.minimum(1,s[:,j]+inc[j])
        gains.append(value(a)-value(s))
    g = np.stack(gains,axis=1)
    best = np.isclose(g,g.max(1)[:,None],atol=1e-8,rtol=1e-5)
    weak = s==s.min(1,keepdims=True)
    any_best = (weak & best).any(1)
    strict = any_best & (best.sum(1)==1)
    return dict(double_weight=weighted,double_increment=unequal,selected=selected,
                unique=strict.sum(),tie=(any_best&~strict).sum(),outside=(~any_best).sum())


def portfolio(s,shocks):
    focused = shocks[:,s.argmax(1)]*s.max(1)
    spread = shocks@s.T/8
    def stats(x):
        a = np.sort(x,axis=0)
        return np.array([.1*a[39].mean()+.9*a[40].mean(), a[:40].mean()])
    return stats(spread)-stats(focused)


def demand(s):
    rows = []
    for seed in range(6001,6041):
        r = np.random.default_rng(seed)
        common = r.uniform(.1,1,(400,1))
        separate = r.uniform(.1,1,(400,8))
        u = r.random((400,1))
        factor, residual = r.normal(size=(400,1)), r.normal(size=(400,8))
        for rho in (0,.25,.5,.75,1):
            mix = np.where(u<rho,common,separate)
            latent = 2*np.sin(np.pi*rho/6)
            z = np.sqrt(latent)*factor+np.sqrt(max(0,1-latent))*residual
            for label,shocks in [('mixture',mix),('gaussian',.1+.9*ndtr(z))]:
                rows.append([seed,label,rho,*portfolio(s,shocks)])
    return pd.DataFrame(rows,columns=['seed','structure','rho','p10','bottom_mean'])


def reward(p):
    truth = .3+.4*p[['learning','digital']].values
    n = len(p)
    i = np.arange(n)
    rows = []
    for seed in range(5001,5101):
        r = np.random.default_rng(seed)
        draws = r.random((120,n,2))
        explore = r.random((120,n))
        choices = r.integers(0,2,(120,n))
        for case in ('stationary','swap'):
            rates = []
            for eps in (0,.1,.3):
                counts = np.ones((n,2))
                totals = .5*counts
                wins = 0
                for j in range(120):
                    act = np.where(explore[j]<eps,choices[j],(totals/counts).argmax(1))
                    target = 1-act if case=='swap' and j>=60 else act
                    success = draws[j,i,act]<truth[i,target]
                    counts[i,act]+=1
                    totals[i,act]+=success
                    wins+=success.sum()
                rates.append(wins/(120*n))
            rows.append([seed,case,*rates,100*(rates[1]-rates[0]),100*(rates[2]-rates[0])])
    return pd.DataFrame(rows,columns=['seed','regime','greedy','eps_10','eps_30','diff10','diff30'])


def describe(table,groups,cols):
    rows = []
    for key,part in table.groupby(groups):
        for name in cols:
            x = part[name]
            half = t.ppf(.975,len(x)-1)*x.sem()
            rows.append([*key,name,len(x),x.mean(),x.mean()-half,x.mean()+half,(x>0).sum()])
    return pd.DataFrame(rows,columns=groups+['metric','n','mean','low','high','positive'])


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    w,s,p = inputs()
    def save(name,data):
        data.to_csv(out/(name+'.csv'),index=False,float_format='%.14g')
    save('goals',pd.DataFrame([goals(w,b,c) for c in ['exponential','log'] for b in [.5,1,2]]))
    save('skills',pd.DataFrame([skills(s,a,b,j) for a,b in [(0,0),(1,0),(0,1),(1,1)]
                                for j in (range(8) if a or b else [-1])]))
    d = demand(s)
    save('demand',d)
    save('tails',describe(d,['structure','rho'],['p10','bottom_mean']))
    r = reward(p)
    save('reward',r)
    metrics = ['diff10','diff30']
    change = (r[r.regime=='swap'].set_index('seed')[metrics] -
              r[r.regime=='stationary'].set_index('seed')[metrics])
    change['regime'] = 'swap_minus_stationary'
    save('exploration',describe(pd.concat([r,change.reset_index()]),['regime'],metrics))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE)
    run(parser.parse_args().output)
