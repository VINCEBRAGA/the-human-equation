"""Experiment 52. Execute the frozen V2 model and the privacy outcome sensitivity."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import multiprocessing
import numpy as np
import pandas as pd
from scipy.stats import t

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FEES = (1, 2, 4, 8)
SEEDS = tuple(range(2034, 2057))
MODELS = ('V2', 'V2+privacy')


def inputs():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        expected, name = line.split('  ')
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Review changed input {name}')
    spec = importlib.util.spec_from_file_location('v3', ROOT/'science-integrated-v3/run.py')
    v3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v3)
    return v3


def run(case):
    version, fee, seeds = case
    v3 = inputs()
    v2 = v3.v2
    k = float(v3.scales('Original 1,000')[0])
    if k != .5209:
        raise ValueError('Unexpected time-saving scale')
    adjustments = [*v2.FIX1, *v2.FIX2, *v2.fix3(k)]
    if version == 'V2+privacy':
        adjustments.extend(v3.privacy_term(.04))
    adjustments.append(('fees=T.fee.values.reshape(n,4,4)',
                        f'fees={fee}*T.fee.values.reshape(n,4,4)'))
    # Extra checks run inside the original engine after every policy.
    checks = [('checks.append([seed,eff,', 'assert violations==0 and max_time<1e-8 and max_cash<1e-8; checks.append([seed,eff,')]
    r = v2.model(ROOT, adjustments, seeds, checks)
    u = r['u']
    if u.shape != (len(seeds), 5, 1000) or not np.isfinite(u).all():
        raise ValueError('Incomplete paired outcomes')
    records = []
    for seed, values in zip(seeds, u):
        g = values[4]-values[0]
        win, loss = g > 1e-9, g < -1e-9
        records.append(dict(model=version, fee=fee, seed=seed, human=values[0].mean(),
                            gap=g.mean(), wins=win.sum(), losses=loss.sum(),
                            ties=1000-win.sum()-loss.sum(), gain_sum=g[win].sum(),
                            loss_sum=g[loss].sum(), median=np.median(g)))
    return records


def estimate(x):
    se = x.std(ddof=1)/np.sqrt(len(x))
    half = t.ppf(.975, len(x)-1)*se
    return [x.mean(), x.mean()-half, x.mean()+half]


def summaries(data):
    rows = []
    for model in MODELS:
        pivot = data[data.model == model].pivot(index='seed',columns='fee',values='gap')
        for fee in FEES:
            d = data[(data.model==model)&(data.fee==fee)].set_index('seed')
            old, new = d.loc[:2036], d.loc[2037:]
            rows.append([model,fee,old.gap.mean(),old.wins.sum(),*estimate(new.gap),
                         *estimate(new.wins/10),int((new.wins>500).sum()),
                         int((new.gap<0).sum()),*estimate(new.gap-pivot.loc[2037:,1])])
    return pd.DataFrame(rows, columns=('model fee original_gap original_wins gap low high '
        'ahead_pct ahead_low ahead_high majorities negative_means change_vs_1x change_low change_high').split())


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--output',type=Path,default=HERE)
    args = parser.parse_args()
    cases = [(m,f,SEEDS[j:j+4]) for m in MODELS for f in FEES for j in range(0,len(SEEDS),4)]
    records = []
    with multiprocessing.get_context('spawn').Pool(args.workers) as pool:
        for batch in pool.imap_unordered(run,cases):
            records.extend(batch)
            print(len(records),'of',len(SEEDS)*8,flush=True)
    data = pd.DataFrame(records).sort_values(['model','fee','seed'])
    summary = summaries(data)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,table in [('paired.csv', data),('summary.csv',summary)]:
        table.to_csv(args.output/name,index=False,float_format='%.12f')


if __name__ == '__main__':
    main()
