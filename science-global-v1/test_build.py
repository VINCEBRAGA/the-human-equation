"""Usage: python science-global-v1/test_build.py"""
import unittest
import numpy as np, pandas as pd
import build as B, test_universal as T
P = pd.read_csv(B.HERE/'people.csv')
class Checks(unittest.TestCase):
    def test_sources_complete(self): self.assertEqual(len(T.D), 22); self.assertFalse(T.D.isna().any().any()); self.assertEqual(len(pd.read_csv(B.S/'links.csv')), 66)
    def test_links_are_a_valid_correlation_matrix(self): self.assertGreater(np.linalg.eigvalsh(B.links()).min(), 0); np.testing.assert_allclose(B.links().diagonal(), 1)
    def test_rebuild_is_identical(self):
        i = 'KEN'; pd.testing.assert_frame_equal(B.country(i, 2000, list(B.FACTS.index).index(i), B.targets()[i]).reset_index(drop=True), P[P.country == i].reset_index(drop=True), check_dtype=False)
    def test_people(self): self.assertFalse(P.person_id.duplicated().any()); self.assertFalse(P.isna().any().any()); self.assertTrue(P.age.between(18, 100).all()); self.assertTrue(P[['health', 'money', 'meaning', 'connection']].stack().between(0, 10).all()); self.assertTrue((P.weekly_hours[P.employed == 0] == 0).all())
    def test_spread_matches(self):
        for i in T.BUILD: self.assertAlmostEqual(P[P.country == i].health.std(), T.D.loc[i, 'health_sd'], delta=.03)
    def test_brazil_does_not_use_its_own_wellbeing(self):
        D = T.D.copy(); a = B.targets()['BRA']; cols = [c for c in D if c.endswith(('_mean', '_sd', '_share'))]; old = T.D.loc['BRA', cols].copy()
        i = [T.D.index.get_loc(k) for k in T.BUILD]
        try: T.D.loc['BRA', cols] = 0.01; T.D.loc['BRA', cols]; p = {d: T.predict(T.X[i], T.D[c].to_numpy()[i], T.X[T.D.index.get_loc('BRA')])['C'] for d, c in T.DIMS.items()}
        finally: T.D.loc['BRA', cols] = old
        self.assertAlmostEqual(p['health'], a['health'][0])
    def test_income_shares_match(self):
        for i, g in P.groupby('country'):
            x = np.sort(g.income_day_ppp); f = B.FACTS.loc[i]; self.assertAlmostEqual(100*x[:len(x)//5].sum()/x.sum(), f.share_low20, delta=.2); self.assertAlmostEqual(100*x[-len(x)//10:].sum()/x.sum(), f.share_top10, delta=1)
if __name__ == '__main__': unittest.main()
