"""Checks for the corrected models. Usage: python science-us-v2/test.py"""
import tempfile, unittest
import numpy as np, pandas as pd
import corrections as C, priorities as W
from headlines import TITLES, status, tasks
Q = C.params(); HERE = C.HERE; read = lambda f: pd.read_csv(HERE/f)

class Corrections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.root = C.cohort(cls.tmp.name, 1000, 3000); cls.base = C.base(Q['savings_scale'])
        cls.run_ = staticmethod(lambda f: C.v2.model(cls.root, f, (2034,)))
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_neutral_settings_change_nothing(self):
        """Keeping all saved time and removing the health link must give back the starting model."""
        a = self.run_(self.base); b = self.run_([*self.base, *C.saved(1.), *C.health(0.)])
        np.testing.assert_allclose(a['u'], b['u'], atol=1e-9)
    def test_human_led_unaffected_by_ai_settings(self):
        a = self.run_([*self.base, *C.saved(0.), *C.flat(60.)]); b = self.run_([*self.base, *C.saved(1.), *C.flat(0.)])
        np.testing.assert_allclose(a['u'][0, 0], b['u'][0, 0], atol=1e-9)
    def test_directions(self):
        g = lambda f: (lambda u: u[0, 1:4].mean()-u[0, 0].mean())(self.run_([*self.base, *f])['u'])
        self.assertLess(g(C.saved(0.)), g(C.saved(.5))); self.assertLess(g(C.flat(60.)), g(C.flat(0.)))
    def test_calibration_holds_in_this_cohort(self):
        f = [*self.base, *C.saved(Q['work_time_kept']), *C.flat(Q['monthly_fee_usd']), *C.health(Q['connection_health'])]
        self.assertAlmostEqual(self.run_(f)['saving'], Q['work_saving_target'], delta=.004)
        self.assertAlmostEqual(C.effect(self.root, Q['savings_scale'], Q['connection_health']), Q['health_gap_target_sd'], delta=.06)

class Priorities(unittest.TestCase):
    def test_weights_match_published_shares_and_sum_to_one(self):
        for which in ('close', 'broad'):
            w = np.concatenate([W.draw(1000, s, which) for s in range(20)]); np.testing.assert_allclose(w.sum(1), 1, atol=1e-12); np.testing.assert_allclose(w.mean(0), W.averages(which), atol=.004)
    def test_same_seed_same_weights(self): np.testing.assert_array_equal(W.draw(50, 1), W.draw(50, 1))
    def test_source_table(self):
        d = pd.read_csv(HERE/'priority_sources.csv'); self.assertFalse(d.aspect.duplicated().any()); self.assertEqual(set(d[d.set == 'close'].dimension), set(W.DIMS)); self.assertTrue(d.coefficient.between(0, .46).all())
    def test_write_reaches_both_inputs(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as t:
            t = C.cohort(t, 1000, 3001); w = W.draw(1000, 3001); W.write(t, w); p = pd.read_csv(t/'science-v4/people.csv').set_index('person_id')
            with sqlite3.connect(t/'science-v5/extensions.sqlite') as c: v = pd.read_sql('select * from personal_value', c).pivot(index='person_id', columns='dimension', values='weight').loc[p.index, W.DIMS]
            np.testing.assert_allclose(p[['weight_'+d for d in W.DIMS]], w); np.testing.assert_allclose(v, w)

class Results(unittest.TestCase):
    def test_all_52_present_and_finite(self):
        d = read('cohort_values.csv'); self.assertEqual(set(d.week), set(range(1, 53))); self.assertTrue(np.isfinite(d.to_numpy()).all())
        self.assertTrue((d.groupby('week').cohort.nunique() == 20).all())
    def test_status_follows_the_rules(self):
        e = read('experiments.csv')
        for r in e.itertuples(): self.assertEqual(r.status, status(r.original_1000, r.us_final, TITLES[r.week][2]), r.week)
    def test_published_values_are_reproduced(self):
        e = read('experiments.csv').set_index('week').original_1000
        for w, v in {1: 1.68, 5: 84.1, 13: 15.2, 18: 574.5, 26: 39.525, 41: 40.3, 45: 88.5, 51: 23.5, 52: .958}.items(): self.assertAlmostEqual(e[w], v, delta=.06)
        self.assertEqual(set(tasks(C.ROOT)), {13, 26, 45, 51})

if __name__ == '__main__': unittest.main(verbosity=1)
