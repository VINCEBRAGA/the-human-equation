"""One headline number for each of the 52 experiments, read from the result tables the frozen scripts write.

null marks the value where the claim would reverse: 0 for a difference, 1 for a ratio, 50 for a majority. None = no such value.
"""
import sqlite3
import numpy as np, pandas as pd
from corrections import ROOT, load
A = load('analyze', ROOT/'research/review/analyze.py')
FILES = {'exec': 'science-execution/results.csv', 'valid': 'science-validation/validation_results.csv', 'b3': 'science-batch3/results.csv', 'b4': 'science-batch4/results.csv',
         'b5': 'science-batch5/results.csv', 'corr': 'science-corrections/results.csv', 'c2': 'science-corrections2/results.csv'}
TITLES = {1: ('Spread in value when only priorities differ', 'points', None), 2: ('Range of savings after ten years', 'months of income', None), 3: ('Value of money, good against poor health', 'ratio', 1),
 4: ('Variation explained by the top priority', '%', None), 5: ('Weakest area is not the best one to improve', '% of people', 50), 6: ('Best number of goals', 'median', None), 7: ('Options left after comparing four outcomes', 'count', None),
 8: ('Gain from targeting against spreading effort', 'ratio', 1), 9: ('Gap in open time between people', 'hours a day', None), 10: ('Personal time gained with AI-First', 'hours a day', 0), 11: ('Daily against weekly practice', 'points', 0),
 12: ('Delay with batches of ten against one', 'ratio', 1), 13: ('AI uses that never repay setup in 20 days', '%', 50), 14: ('Personal time lost per task in an outage', 'hours a day', 0), 15: ('Share of a spare hour used for output', '%', 50),
 16: ('Digital skill explained by resources', '%', None), 17: ('Top ten connectors found by sampling', 'of 10', None), 18: ('Reach at 10% transmission', 'people of 1,000', None), 19: ('More contact but a larger shortfall', '% of people', 50),
 20: ('Similar against random match, similarity scored', 'points', 0), 21: ('Interaction after the ceiling', 'points', 0), 22: ('Network still connected after losing its top tenth', '%', 50), 23: ('Typical distance from the average person', 'standard units', None),
 24: ('Confidence above accuracy', 'points', 0), 25: ('Own skill ends lower with AI-Native', '% of people', 50), 26: ('Faster but more effort, triple checking', '% of tasks', 50), 27: ('Months saved by experience', 'months', 0),
 28: ('Top priority changes', '% of people', 50), 29: ('AI-Native weaker in an outage, full fallback', '% of tasks', 50), 30: ('Weakest skill is a best choice, geometric mean', '% of people', 50), 31: ('Slower learning ahead after a break', 'points', 0),
 32: ('Skill added by assistance today', 'points', 0), 33: ('Price after skills rise', 'ratio', 1), 34: ('One person ahead on both skills', '% of pairs', 50), 35: ('Match at least one job at the widest cutoff', '% of people', 50),
 36: ('Spreading against specializing, separate shocks', 'points', 0), 37: ('Average loss from a wrong decision', 'invented units', None), 38: ('Forecast error removed by the model', 'Brier x 1000', 0), 39: ('Average belief change', 'points', None),
 40: ('Gain from 10% exploration', 'points', 0), 41: ('Best offer found by skipping first', '% of people', None), 42: ('Value of refusing', 'invented units', 0), 43: ('Accuracy of a simple rule', '%', 50), 44: ('Net value of three offers against one', 'ratio', 1),
 45: ('AI-First chosen when privacy is free', '% of tasks', 50), 46: ('Top achievers below median satisfaction', '%', 50), 47: ('Value lost by improving only money', 'points', 0), 48: ('Total change from transfers', 'utility units', 0),
 49: ('Average advice differs from personal advice', '% of people', 50), 50: ('Time given up for a privacy limit', 'hours a day', 0), 51: ('Mixing AI modes saves most time', '% of people', 50), 52: ('Adaptive gain over Human-led', 'points', 0)}

MIN_HOURS = .25
def tasks(root):
    """Experiments 13, 26, 45 and 51, counting only tasks that take a person at least 15 minutes a day.
    The frozen scripts count every task. Every task in the original 1,000 passes, so published numbers do not change,
    but many US adults have no paid work or almost no care time, and a task nobody does cannot repay AI setup."""
    with sqlite3.connect(root/'science-v5/extensions.sqlite') as c: t = pd.read_sql('select person_id, activity, mode, duration, setup, verification from task', c)
    t = t.merge(t.loc[t['mode'] == 0, ['person_id', 'activity', 'duration']].rename(columns=dict(duration='human'))); t = t[t.human >= MIN_HOURS]
    t['gross'] = t.human-t.duration; t['cost'] = t.setup/20+t.verification; t['net'] = t.gross-t.cost; ai, first = t[t['mode'] > 0], t[t['mode'] == 2]
    best = t.loc[t.groupby(['person_id', 'activity']).net.idxmax()].groupby('person_id')['mode']; two = best.size() > 1
    return {13: 100*(ai.net <= 0).mean(), 26: 100*((first.net > 0) & (first.gross < 3*first.cost)).mean(), 45: 100*(first.net > 0).mean(), 51: 100*(best.nunique()[two] > 1).mean()}

def extract(root, gain, bandit=True):
    """Return {week: value}. gain is the core-model Adaptive gain in points."""
    T = {b: (lambda d: d.set_index(d.columns[1]).value)(pd.read_csv(root/f)[lambda d: [c for c in ('week', 'metric', 'case', 'value') if c in d]]) for b, f in FILES.items()}
    g = lambda b, m: float(T[b][m]); p = pd.read_csv(root/'science-v4/people.csv').set_index('person_id'); e = pd.read_csv(root/'science-v4/relationships.csv')
    with sqlite3.connect(root/'science-v5/extensions.sqlite') as c:
        s = pd.read_sql('select * from skill', c).pivot(index='person_id', columns='skill', values='baseline').values
    w = p[[f'weight_{d}' for d in ('meaning', 'money', 'wellbeing', 'connection', 'growth', 'freedom', 'contribution')]].to_numpy(); t = A.ties(s)['geometric']; J = tasks(root)
    return {1: 100*g('exec', 'SD of utility for identical mean outcome vector'), 2: g('b5', 'Median individual P90-P10 final net wealth in monthly income units'), 3: g('corr', 'complementary high/low health marginal gain'),
        4: 100*g('b3', 'Mean largest first-order Sobol index'), 5: 100*g('b3', 'Weakest dimension differs from highest utility gain'), 6: float(A.goals(w, .08)['free_median']), 7: g('exec', 'Mean nondominated alternatives'),
        8: g('b3', 'Mean gain ratio targeted vs equal allocation'), 9: g('exec', 'P90 minus P10 daily hours'), 10: g('exec', 'Mean daily released hours AI-first year 10'),
        11: g('c2', 'daily decay 0.001: final training week mean')-g('c2', 'weekly decay 0.001: final training week mean'), 12: g('b4', 'Mean total delay batch 10')/g('b4', 'Mean total delay batch 1'),
        13: J[13], 14: g('b5', 'Mean released hours active outage=0')-g('b5', 'Mean released hours active outage=1'), 15: 100*g('b5', 'Median productive fraction under weighted objective'),
        16: 100*g('exec', 'Between-quartile share of digital variance'), 17: float(A.ranking(p, e)['overlap']), 18: g('corr', 'p=0.1 reach quantile=0.5'), 19: g('c2', 'mediation quality -0.3: increased contact and loneliness'),
        20: g('c2', 'similarity weight 1: nearest minus random compatibility'), 21: 100*g('b5', 'Mean factorial interaction'), 22: 100*g('exec', 'Largest component fraction after removing top 10% degree'), 23: g('exec', 'Median standardized RMS distance from mean profile'),
        24: 100*g('b5', 'Mean confidence minus accuracy'), 25: 100*g('exec', 'Native independent capability below human share'), 26: J[26], 27: g('corr', 'experience effect=0.15 months saved'),
        28: 100*g('b5', 'Share changing highest priority'), 29: g('c2', 'fallback fraction 1: native outage output below human'), 30: 100*(t['unique']+t['positive_tie'])/len(p), 31: 100*(g('b4', 'Capability after retention rate 0.06')-g('b4', 'Capability after retention rate 0.12')),
        32: 100*g('exec', 'Native assisted minus independent mean'), 33: g('b5', 'Relative price after capability increase'), 34: 100*g('b4', 'Share with either person strictly ahead at both tasks'), 35: g('c2', 'mean shortfall <= 0.2: at least one profile'),
        36: 100*float(A.demand(s)[1]['0.0']['mean']), 37: g('exec', 'Mean loss for failed decisions'), 38: 1000*(g('valid', 'training prevalence held-out Brier')-g('valid', 'trained logistic held-out Brier')), 39: 100*g('b3', 'Mean absolute belief update'),
        40: float(A.bandit(p)[1]['eps_10']['mean']) if bandit else np.nan, 41: 100*g('valid', 'Held-out success'), 42: g('b3', 'Mean payoff improvement from right to decline'), 43: 100*g('valid', 'evidence sign accuracy'),
        44: g('b4', 'Mean best net offer less search cost 3')/g('b4', 'Mean best net offer less search cost 1'), 45: J[45], 46: g('c2', 'utility weight 1: top achievers below median satisfaction'),
        47: 100*g('b5', 'Mean utility gain lost optimizing money proxy'), 48: g('b4', 'Net modeled utility change from transfers'), 49: 100*g('b3', 'Share of different recommended dimensions'), 50: g('b3', 'Mean daily time gain forgone with privacy ceiling 0.1'),
        51: J[51], 52: gain}

def status(old, new, null):
    """Rules fixed before the corrected runs: reversed = crosses its null value; holds = within 25%; otherwise size changes."""
    if null is not None and (old-null)*(new-null) < 0: return 'Reversed'
    return 'Holds' if abs(new-old) <= .25*abs(old) else 'Size changes'
