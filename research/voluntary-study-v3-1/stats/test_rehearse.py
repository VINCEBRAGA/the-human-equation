"""Synthetic regression tests. Run from this directory."""
from itertools import product
import unittest
from unittest.mock import patch
import rehearse as h


class RehearsalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.options, cls.rules, _ = h.forecasts()
        cls.result = h.run()

    def test_pin(self):
        with patch.object(h, "PIN", "not the reviewed file"):
            with self.assertRaises(ValueError):
                h.forecasts()

    def test_probabilities(self):
        for rule in self.rules.values():
            for item in range(1,8):
                self.assertAlmostEqual(sum(rule[item,c] for c in "ABC"), 1.)

    def test_all_patterns(self):
        ties = sum(len(h.leaders(p, self.options)) > 1 for p in product("ABC", repeat=7))
        self.assertEqual(ties, 1200)
        self.assertEqual(len(h.leaders("AAAAAAA", self.options)), 7)

    def test_brier_scale(self):
        perfect = {key: float(key[1]=="A") for key in self.options}
        self.assertEqual(h.brier("AAAAAAA",perfect), 0)
        self.assertEqual(h.brier("BBBBBBB",perfect), 2)
        self.assertAlmostEqual(h.brier("BACABBB",self.rules["uniform_exact"]), 2/3)

    def test_skips(self):
        self.assertEqual(h.leaders("AA-CBCB",self.options),set())
        with self.assertRaises(ValueError):
            h.brier("AA-CBCB", self.rules["highest_weight"])

    def test_invalid_items(self):
        for path in ["AAA","AAAAAAAAB","abcabcA","ZACABBB"]:
            with self.assertRaises(ValueError):
                h.leaders(path,self.options)

    def test_order_and_missingness(self):
        pairs = [("A","A"),("B","B"),("B","A"),("A","both"),("B","neither"),("A","skip")]
        scores = h.comparison(pairs)
        self.assertEqual(scores["matched_advantage"]["mean"], .2)
        self.assertEqual(scores["missing_bounds"],[0., .333333])
        self.assertEqual(h.comparison([("B","skip")])["missing_bounds"],[-1.,1.])
        self.assertIsNone(h.comparison([("A","skip")])["matched_advantage"])
        self.assertIsNone(h.comparison([])["shares"])

    def test_invalid_comparison(self):
        for row in [("A",""),("C","A"),("A",None)]:
            with self.assertRaises(ValueError):
                h.comparison([row])

    def test_denominators(self):
        out = self.result
        self.assertEqual([out[k] for k in ("total","prior_exposure","skipped_item","complete","lead_ties")],
                         [20,2,2,16,4])
        self.assertEqual(out["primary"]["assigned"],12)
        self.assertEqual(out["primary"]["matched_advantage"]["n"],10)
        for rule in out["rules"].values():
            self.assertEqual(rule["paired_minus_uniform"]["n"],16)
        self.assertEqual(out["rules"]["highest_weight"]["paired_minus_uniform"]["mean"],.027017)

    def test_follow_up(self):
        r = self.result["repeats"]
        self.assertEqual((r["offered"],r["missing"],r["incomplete"],r["complete"]),(8,1,1,6))
        self.assertEqual(r["item_agreement"]["mean"],round(29/42,6))
        self.assertEqual(r["unique_both_agreement"]["n"],4)

    def test_replay(self):
        self.assertEqual(h.run(),self.result)


if __name__ == "__main__":
    unittest.main()
