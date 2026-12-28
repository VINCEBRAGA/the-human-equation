"""Use only the PR's summary tables and fictional records. No microdata or writes."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd


def require(condition, message):
    if not condition:
        raise ValueError(message)


def refit(summary, equation, omit):
    # Reconstruct squared correlations from published, rounded moments.
    matrices = {}
    for iso, r in summary.drop(index=omit).iterrows():
        a,b,c = r.r_life_satisfaction_health, r.r_life_satisfaction_freedom, r.r_life_satisfaction_finances
        d,e,f = r.r_health_freedom, r.r_health_finances, r.r_freedom_finances
        matrices[iso] = np.array([[1,d,e,a],[d,1,f,b],[e,f,1,c],[a,b,c,1]])
    results = {}
    for iso, target in matrices.items():
        train = np.mean([m for code,m in matrices.items() if code != iso], axis=0)
        b = np.linalg.solve(train[:3,:3],train[:3,3])
        results[iso] = (b @ target[:3,3])**2 / (b @ target[:3,:3] @ b)
    scores = pd.Series(results)
    retained = scores / equation.loc[scores.index,'own']
    return scores, int((retained >= .90).sum())


def check(root):
    path = root/'science-global-v1'
    wvs = path/'wvs'
    S = pd.read_csv(wvs/'country_summary.csv').set_index('iso3')
    E = pd.read_csv(wvs/'equation.csv').set_index('iso3')
    require(S.index.is_unique and len(E)==66 and S.index.equals(E.index)
            and (S.people==E.people).all() and E.people.sum()==95579,'sample')
    shared = (E.shared_kept >= .9).sum()
    equal = (E.equal_kept >= .9).sum()
    require((shared,equal)==(63,44),'retention')
    print('Complete responses',E.people.sum(),'shared and equal meeting threshold',shared,equal)
    before, count = refit(S,E,[])
    after, reduced = refit(S,E,['IRQ'])
    require(count==63 and reduced==63 and (before-E.shared).abs().max()<.0002,'refit')
    print('Excluding IRQ from both training and evaluation',reduced,'of',len(after),
          'maximum change from rounded refit',round((before[after.index]-after).abs().max(),6))
    P = pd.read_csv(wvs/'predictability.csv')
    require(len(P)==8 and (P.countries==63).all() and not ((P.error_cut_pct>=20)&(P.wins_pct>=60)).any(),'country means')
    links = pd.read_csv(wvs/'agreement.csv')
    require(links.iloc[0].wvs < .5 and links.iloc[0].countries==16,'health ranks')
    # GFS Table 5, lower triangle. Preserve agreement.csv order.
    direct = np.array([.387,.326,.210])
    medians = links.wvs.to_numpy()[1:]
    agreement = ((np.abs(medians-direct)<=.15)&(medians*direct>0)).tolist()
    require(agreement==[True,False,True],'direct correlations')
    print('Mean prediction tests 0/8. Direct GFS agreement',agreement)
    fake = pd.read_csv(path/'people.csv')
    require(len(fake)==10000 and fake.person_id.is_unique and (fake.groupby('country').size()==2000).all(),'synthetic population')
    print('Achieved correlations', {k:round(g.meaning.corr(g.volunteers),3) for k,g in fake.groupby('country')})
    sys.path.insert(0,str(path))
    import test_universal as t
    # Do not change the PR. Reuse its selector after excluding the held country.
    t.D = t.D.drop(index='BRA')
    t.X = np.c_[np.log(t.D.gdp_ppp_2023),t.D.life_expectancy_2023]
    results = t.leave_one_out()
    passed = results[results.passes]
    require(set(passed.dimension)=={'health'} and passed.sort_values('error_cut_pct').iloc[-1].model=='C','Brazil selection')
    print('After excluding Brazil from selection')
    print(passed.to_string(index=False))


if __name__ == '__main__':
    check(Path(sys.argv[1]).resolve())
