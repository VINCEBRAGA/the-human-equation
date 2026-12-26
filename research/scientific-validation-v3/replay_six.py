"""Read-only cross-check from a trusted PR 51 checkout, no raw survey inputs.
Usage: python -B replay_six.py /path/to/PR51-checkout
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def largest(edges,ids,drop=100):
    """Remove 100 top-degree nodes, breaking ties by first endpoint encounter."""
    neighbors = {}
    for a,b in zip(edges.person_a,edges.person_b):
        neighbors.setdefault(a,set()).add(b)
        neighbors.setdefault(b,set()).add(a)
    for i in ids: neighbors.setdefault(i,set())
    check(len(neighbors)==1000, 'unexpected cohort size')
    remaining=set(sorted(neighbors,key=lambda i:-len(neighbors[i]))[drop:])
    sizes=[]
    while remaining:
        todo=[remaining.pop()]
        count=0
        while todo:
            nxt=neighbors[todo.pop()] & remaining
            todo.extend(nxt)
            remaining-=nxt
            count+=1
        sizes.append(count)
    return 100*max(sizes)/(1000-drop)


def tasks(people,scale,aux=None):
    h=people[['hours_work','hours_learn','hours_social','hours_care']].to_numpy()
    elig=h>=.25
    savings=h[:,:,None]*people.digital.to_numpy()[:,None,None]*scale*np.array([0,.15,.30,.25])
    net=savings-np.array([0,.05,.20,.30])/20-np.array([0,.03,.08,.12])
    winners=net.argmax(axis=2)
    use=elig.sum(axis=1)>=2
    mixed=[len(set(w[m]))>1 for w,m in zip(winners[use],elig[use])]
    if aux is not None:
        multiple_ai=[len(set(w[m])-{0})>1 for w,m in zip(winners[use],elig[use])]
        aux.append([100*np.mean(multiple_ai),int(use.sum()),int(elig.sum())])
    return {13:100*np.mean(net[elig][:,1:]<=0),45:100*np.mean(net[elig][:,2]>0),
            51:100*np.mean(mixed)}


def shortfall(p,weight):
    x=p.support.to_numpy()
    need=np.clip(.35+.4*weight+np.random.default_rng(2033).normal(0,.12,len(x)),0,1)
    gap=np.maximum(need-np.clip(x-.15,0,1),0)
    return 100*np.mean((np.minimum(1,x+.15)>x)&(gap>np.maximum(need-x,0)+1e-9))


def main(root):
    folder=root/'science-us-v2'
    v1=root/'science-us-v1'
    expected={'cohort_values.csv':'0c9094c10590ae3fc812df3492a5dcad35f6c8242dd1781e0a76f50de61307f7',
              'experiments.csv':'5e57ae3371886ca28979af7292e6d2a1cf21d2ae09037178fcb35d905fc17d8c'}
    for name,digest in expected.items():
        check(hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest,name)
    sys.path[:0]=[str(v1),str(folder)]
    import generate as g
    import priorities as w
    tab=pd.read_csv(folder/'experiments.csv').set_index('week')
    rows=pd.read_csv(folder/'cohort_values.csv').set_index(['cohort','week'])
    seeds=range(3000,3020)
    check(rows.index.is_unique and set(rows.index)=={(s,i) for s in seeds for i in range(1,53)},'grid')
    for i,row in tab.iterrows():
        group=rows.xs(i,level='week')
        calc=[*group.mean(),group.us_final.min(),group.us_final.max()]
        ref=[row.us_original_model,row.us_corrected,row.us_final,row.low,row.high]
        check(np.allclose(calc,ref,rtol=0,atol=1.01e-6),i)
        a,b=row.original_1000,row.us_final
        tag=('Reversed' if (a-row.null)*(b-row.null)<0 else
             'Holds' if abs(a-b)<=.25*abs(a) else 'Size changes')
        check(tag==row.status,i)
    check(set(tab[tab.status=='Reversed'].index)=={13,19,22,45,51,52},'reversals')
    print('52 summaries from stored outputs',Counter(tab.status))
    scale=json.loads((folder/'params.json').read_text())['savings_scale']
    calibration=g.Cal(json.loads((v1/'params.json').read_text()))
    centers=w.shift(w.averages(),w.SPREAD[1])
    before=[]
    extras=[]
    for seed in seeds:
        p,r=g.people(1000,seed,calibration)
        edges=g.network(p,r)
        before.append(largest(edges,p.person_id,0))
        frac=largest(edges,p.person_id)
        new=np.exp(centers+np.random.default_rng([77,seed]).normal(size=(1000,7))*w.SPREAD[1])
        weights=new[:,3]/new.sum(axis=1)
        for stage,k,c in [('us_original',1,p.weight_connection.to_numpy()),
                           ('us_corrected',scale,p.weight_connection.to_numpy()),
                           ('us_final',scale,weights)]:
            result={**tasks(p,k,extras if stage=="us_final" else None),19:shortfall(p,c),22:frac}
            for i,value in result.items():
                target=rows.loc[(seed,i),stage]
                check(abs(target-value)<.00000051,(seed,stage,i,target,value))
    print('Before removal, largest component percent, mean/min/max',np.mean(before),min(before),max(before))
    for name,col in zip(['multiple AI modes percent','eligible people','eligible tasks'],zip(*extras)):
        print(name,'mean/min/max',np.mean(col),min(col),max(col))
    print('300 regenerated comparisons across weeks 13, 19, 22, 45 and 51. Use replay52.py for week 52.')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
