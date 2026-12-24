"""Exact rankings under edge deletion versus sampling on the intact graph."""
import argparse
from multiprocessing import get_context
from pathlib import Path
import networkx as nx
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def graph():
    edges = pd.read_csv(ROOT/'science-v4/relationships.csv')
    g = nx.from_pandas_edgelist(edges, 'person_a','person_b')
    g.add_nodes_from(pd.read_csv(ROOT/'science-v4/people.csv').person_id)
    if len(g)!=1000 or g.number_of_edges()!=len(edges):
        raise ValueError('Unexpected graph')
    return g


def ranks(job):
    mode, seed, original = job
    g = graph()
    n = 0
    k = None
    if mode == 'sample':
        k = 100
    else:
        edges = sorted(g.edges())
        n = round(len(edges)*float(mode))
        selected = np.random.default_rng(seed).choice(len(edges),size=n,replace=False)
        g.remove_edges_from([edges[i] for i in selected])
    scores = pd.Series(nx.betweenness_centrality(g,k=k,seed=seed)).sort_index()
    return dict(method=mode,seed=seed,removed=n,components=nx.number_connected_components(g),
                leader=scores.idxmax(),peak=scores.max(),correlation=original.corr(scores,method='spearman'),
                overlap=len(set(original.nlargest(10).index)&set(scores.nlargest(10).index)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--output',type=Path,default=HERE)
    args = parser.parse_args()
    from study import inputs
    inputs()
    full = pd.Series(nx.betweenness_centrality(graph())).sort_index()
    jobs = [('sample',i,full) for i in range(42,62)]
    jobs += [(fraction,i,full) for fraction in ('0.01','0.05') for i in range(7101,7111)]
    with get_context('spawn').Pool(args.workers) as pool:
        table = pd.DataFrame(pool.map(ranks,jobs,chunksize=1))
    args.output.mkdir(parents=True,exist_ok=True)
    full.rename('betweenness').rename_axis('profile').to_csv(args.output/'exact.csv',float_format='%.14g')
    table.to_csv(args.output/'network.csv',index=False,float_format='%.14g')
    print(full.idxmax(),full.max())
    print(table.groupby('method').agg({'overlap':['min','median','max'],'correlation':'median','components':'max'}))
    print(table.groupby('method').leader.value_counts())
