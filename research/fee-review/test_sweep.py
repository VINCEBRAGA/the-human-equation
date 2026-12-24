"""Run directly after publication_verify.py. No simulation is required for these tests."""
import itertools
import statistics
import unittest
import numpy as np
import pandas as pd
from sweep import ROOT, HERE, inputs

D = pd.read_csv(HERE/'paired.csv')
S = pd.read_csv(HERE/'summary.csv').set_index(['model','fee'])


class FeeReview(unittest.TestCase):
    def test_inputs_and_claim(self):
        inputs()
        register = pd.read_csv(ROOT/'research/experiment_register.csv').set_index('week')
        self.assertEqual(register.loc[52,'review_digest'],
            '812375626a322de7cb1af2975b2c782ec187716c8f15109ed528e03eff925084',
            'The reviewed claim has changed. Reconcile before using this supplement.')

    def test_grid(self):
        expected = set(itertools.product(['V2','V2+privacy'],[1,2,4,8],range(2034,2057)))
        self.assertEqual(len(D),184)
        self.assertEqual(set(zip(D.model,D.fee,D.seed)),expected)
        self.assertEqual(len(S),8)
        self.assertTrue(np.isfinite(D.drop(columns='model')).all().all())

    def test_pairing(self):
        self.assertTrue((D.groupby('seed').human.nunique()==1).all())
        self.assertTrue((D.wins+D.ties+D.losses==1000).all())
        self.assertTrue((D[['wins','losses','ties']]>=0).all().all())
        self.assertTrue(((D.gain_sum>=0)&(D.loss_sum<=0)).all())
        np.testing.assert_allclose((D.gain_sum+D.loss_sum)/1000,D.gap,atol=1.1e-9,rtol=0)

    def test_four_anchors(self):
        v2 = pd.read_csv(ROOT/'science-integrated-v2/results.csv')
        base = v2[v2.population=='Original 1,000'].set_index('version').loc['all fixes (v2)']
        scenarios = pd.read_csv(ROOT/'science-evidence/data/scenario.csv')
        cases = scenarios[scenarios.population=='Original 1,000'].set_index('scenario')
        for key, ref, precision in [
            (('V2',1),base,6),
            (('V2',4),cases.loc['v2 without privacy, four times the fee'],4),
            (('V2+privacy',1),cases.loc['reference (v2 + privacy)'],4),
            (('V2+privacy',4),cases.loc['v2 + privacy, four times the fee'],4)]:
            anchor = D[(D.model==key[0]) & (D.fee==key[1]) & (D.seed<2037)]
            row = S.loc[key]
            self.assertAlmostEqual(row.original_gap,anchor.gap.mean(),10)
            self.assertEqual(row.original_wins,anchor.wins.sum())
            self.assertAlmostEqual(row.original_gap,ref.Adaptive,precision)
            self.assertAlmostEqual(row.original_wins/3000,ref.adaptive_ahead,precision)

    def test_fourfold_interpretation(self):
        d = D[(D.seed>=2037)&(D.fee==4)]
        b = d[d.model=='V2']
        self.assertEqual((b.wins.sum(),b.losses.sum()),(10227,9773))
        self.assertAlmostEqual(b.gain_sum.sum()/10227,.114,3)
        self.assertAlmostEqual(b.loss_sum.sum()/9773,-.788,3)
        paired = d.pivot(index='seed',columns='model',values='wins')
        diff = (paired['V2+privacy']-paired.V2)/10
        self.assertAlmostEqual(diff.mean(),-2.505)
        self.assertAlmostEqual(diff.std()*2.0930240544/20**.5,.186264,6)
        self.assertTrue((D[D.seed>=2037].gap<0).all())

    def test_seed_uncertainty(self):
        for model in ('V2','V2+privacy'):
            a = D[(D.model==model)&(D.seed>=2037)]
            ref = a[a.fee==1].set_index('seed')
            for fee in [1,2,4,8]:
                d = a[a.fee==fee].set_index('seed')
                row = S.loc[model,fee]
                self.assertEqual(row.majorities,(d.wins>500).sum())
                self.assertEqual(row.negative_means,(d.gap<0).sum())
                for v,names in [(d.gap,'gap low high'),(d.wins/10,'ahead_pct ahead_low ahead_high'),
                                (d.gap-ref.gap,'change_vs_1x change_low change_high')]:
                    mean = statistics.mean(v)
                    half = 2.0930240544*statistics.stdev(v)/20**.5
                    np.testing.assert_allclose(row[names.split()],[mean,mean-half,mean+half],atol=1e-9,rtol=0)


if __name__=='__main__':
    unittest.main()
