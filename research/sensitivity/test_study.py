"""Independent invariants, previous-result reconciliation and sensitivity checks."""
import itertools
import json
import unittest
import numpy as np
import pandas as pd
from scipy.stats import t
from study import HERE, ROOT, inputs, goals, portfolio, skills


def table(name):
    return pd.read_csv(HERE/(name+'.csv'))


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w,cls.s,_ = inputs()
        cls.base = json.loads((ROOT/'research/review/results.json').read_text())

    def test_claim_binding(self):
        refs = json.loads((HERE/'claims.json').read_text())
        self.assertEqual(set(refs),{'6','17','30','36','40','52'})
        register = pd.read_csv(ROOT/'research/experiment_register.csv').set_index('week')
        for week,digest in refs.items():
            self.assertEqual(register.loc[int(week),'review_digest'],digest)

    def test_goals(self):
        a = table('goals')
        self.assertEqual(len(a),6)
        self.assertTrue((a.changed==a.fewer+a.more).all())
        self.assertTrue((a.mean_gain>=0).all())
        self.assertEqual(a.query("curve=='exponential' and budget==1").changed.item(),
                         self.base['6'][2]['changed'])
        # Brute-force all individual goals and two-goal splits on a dense grid.
        w = np.array([[.52,.48],[.83,.17]])
        for curve,fn in [('exponential',lambda x: -np.expm1(-x)),('log',np.log1p)]:
            for budget in [.5,1,2]:
                x = np.linspace(0,budget-.16,100001)
                both = w[:,0,None]*fn(x)+w[:,1,None]*fn(budget-.16-x)
                single = w.max(1)*fn(budget-.08)
                best = np.maximum(single,both.max(1))
                equal = np.maximum(single,fn((budget-.16)/2))
                self.assertAlmostEqual(goals(w,budget,curve)['mean_gain'],(best-equal).mean(),9)

    def test_exact_and_sampled(self):
        a = table('network')
        exact = table('exact').set_index('profile').betweenness
        self.assertEqual(len(exact),1000)
        self.assertEqual(exact.idxmax(),self.base['17']['exact_id'])
        self.assertAlmostEqual(exact.max(),self.base['17']['exact_max'],12)
        sample = a.query("method=='sample'")
        self.assertEqual(sample.seed.tolist(),list(range(42,62)))
        self.assertEqual(sample.iloc[0].leader,self.base['17']['sampled_id'])
        self.assertEqual(sample.iloc[0].overlap,3)
        self.assertEqual((sample.leader==exact.idxmax()).sum(),1)
        for label,removed,wins in [('0.01',75,10),('0.05',374,8)]:
            d = a[a.method==label]
            self.assertEqual(d.seed.nunique(),10)
            self.assertTrue((d.removed==removed).all())
            self.assertEqual((d.leader==exact.idxmax()).sum(),wins)
        self.assertTrue((a.components==1).all())

    def test_weighted_skills(self):
        a = table('skills')
        self.assertEqual(len(a),25)
        self.assertEqual(a.iloc[0]['unique'],self.base['30']['geometric']['unique'])
        self.assertTrue((a['unique']+a.tie+a.outside==1000).all())
        self.assertEqual(a.iloc[1:].groupby(['double_weight','double_increment']).selected.nunique().tolist(),[8,8,8])
        for u,v,j in [(0,0,-1),(1,0,0),(0,1,3),(1,1,7)]:
            # Column order is immaterial when the selected skill moves with it.
            left = skills(self.s,u,v,j)
            right = skills(self.s[:,::-1],u,v,7-j if j>=0 else -1)
            self.assertEqual(left['unique'],right['unique'])

    def test_tails(self):
        d = table('demand')
        self.assertEqual(len(d),400)
        self.assertEqual(set(zip(d.seed,d.structure,d.rho)),set(itertools.product(
            range(6001,6041),['mixture','gaussian'],[0,.25,.5,.75,1])))
        orig = pd.read_csv(ROOT/'research/review/seeds-36.csv')
        m = d[d.structure=='mixture'].merge(orig,on=['seed','rho'],validate='one_to_one')
        self.assertEqual(len(m),200)
        np.testing.assert_allclose(m.p10,m.diversified-m.specialist,atol=2e-12,rtol=0)
        x = np.linspace(.1,1,400)
        diff = self.s.mean()-self.s.max(1).mean()
        np.testing.assert_allclose(portfolio(self.s,np.repeat(x[:,None],8,axis=1)),
                                   diff*np.array([np.quantile(x,.1),x[:40].mean()]))
        a = table('tails')
        self.assertTrue((a[a.rho<=.25].low>0).all())
        self.assertTrue((a[a.rho>=.5].high<0).all())

    def test_exploration(self):
        d = table('reward')
        original = pd.read_csv(ROOT/'research/review/seeds-40.csv')
        cols = ['seed','greedy','eps_10','eps_30']
        np.testing.assert_allclose(d[d.regime=='stationary'][cols],original[cols],atol=1e-12,rtol=0)
        for eps in ['10','30']:
            np.testing.assert_allclose(d['diff'+eps],100*(d['eps_'+eps]-d.greedy),atol=2e-12)
            p = d.pivot(index='seed',columns='regime',values='diff'+eps)
            self.assertEqual(p.shape,(100,2))
            a = table('exploration').set_index(['regime','metric'])
            row = a.loc[('swap_minus_stationary','diff'+eps)]
            self.assertAlmostEqual(row['mean'],(p['swap']-p.stationary).mean(),10)

    def test_intervals(self):
        for name,source,groups in [('tails','demand',['structure','rho']),('exploration','reward',['regime'])]:
            raw = table(source)
            for _,r in table(name).iterrows():
                if r.get('regime')=='swap_minus_stationary':
                    p = raw.pivot(index='seed',columns='regime',values=r.metric)
                    values = p['swap']-p.stationary
                else:
                    values = raw[(raw[groups]==r[groups]).all(axis=1)][r.metric]
                self.assertEqual(len(values),r.n)
                self.assertEqual((values>0).sum(),r.positive)
                bounds = t.interval(.95,len(values)-1,loc=values.mean(),scale=values.sem())
                np.testing.assert_allclose(bounds,[r.low,r.high],atol=1e-11,rtol=0)


if __name__=='__main__':
    unittest.main()
