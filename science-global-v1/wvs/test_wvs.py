"""Checks that need no survey file. Usage: python science-global-v1/wvs/test_wvs.py"""
import unittest
import numpy as np, pandas as pd
from freedom import HERE, make
S = pd.read_csv(HERE/'country_summary.csv').set_index('iso3'); E = pd.read_csv(HERE/'equation.csv')
class Checks(unittest.TestCase):
    def test_only_country_summaries_are_stored(self):
        self.assertEqual(len(S), 66); self.assertGreater(S.people.min(), 400); self.assertEqual({f.name for f in HERE.glob('*.csv')}, {'country_summary.csv', 'agreement.csv', 'predictability.csv', 'equation.csv', 'extra.csv', 'freedom.csv', 'country_facts_2019.csv'})
    def test_reported_passes(self): self.assertGreaterEqual((E.shared_kept >= .9).mean(), .8); self.assertLess((E.equal_kept >= .9).mean(), .8); self.assertFalse(pd.read_csv(HERE/'predictability.csv').passes.any())
    def test_freedom(self):
        f = make(); pd.testing.assert_frame_equal(f, pd.read_csv(HERE/'freedom.csv')); m = f.groupby(f.person_id.str[:3]).freedom.mean()
        for i in ('PHL', 'IDN', 'USA', 'KEN'): self.assertAlmostEqual(m[i], S.loc[i, 'freedom_mean'], delta=.02)
if __name__ == '__main__': unittest.main()
