"""HE V3.1. A fixed arithmetic exercise. No enrollment or participant input."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

PIN = "b0ed353af9e5b6d77b3014a7f006a868722d30be3f90b86c3e1c723a1950866a"
RULES = ("uniform_exact", "highest_weight", "proportional")
# Deliberately constructed examples, not draws from the rules under comparison.
# Seven decisions, prior exposure, side of matching reading, fictional verdict.
# A dash is an item skip. None means no reading was assigned.
EXAMPLES = (
    ("ABBBBBB", False, "A", "A"), ("CBCCCAA", False, "B", "B"),
    ("CAAACAA", False, "A", "B"), ("BCBACAB", False, "B", "A"),
    ("BBACCBA", False, "A", "both"), ("BABBCAC", False, "B", "neither"),
    ("BABBCBB", False, "A", "skip"), ("BABBBBA", False, "B", "B"),
    ("AABCBBC", False, "A", "A"), ("AACAAAB", False, "B", "skip"),
    ("ABCACAA", False, "A", "neither"), ("CCAAACB", False, "B", "both"),
    ("AAAAAAA", False, None, None), ("AAACABB", False, None, None),
    ("BBCCBAC", False, None, None), ("ACCCABC", False, None, None),
    ("AABCBBC", True, None, None), ("CBBAAAA", True, None, None),
    ("A-BBBAB", False, None, None), ("CBAAAB-", False, None, None),
)
# Optional synthetic follow-up offers to the first 8 examples, after 10 days.
# None means no return. No contact details or tokens.
REPEATS = ("ABBBBBB", "CBCCCAA", "CAAACAB", "BBACCBA",
           "AAAAAAA", "BABBCBB", None, "BABBB-A")


def forecasts():
    raw = Path(__file__).with_name("benchmark.csv").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Changed forecast. Review the benchmark version.")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    options, rules, ties = {}, {k: {} for k in RULES}, {}
    for row in rows:
        rule = row["rule"]
        value = int(row["count"]) / int(row["patterns_or_draws"])
        if row["item"] == "lead_tie":
            ties[rule] = value
        else:
            key = int(row["item"]), row["option"]
            options[key] = row["dimension"]
            rules[rule][key] = value
    return options, rules, ties


def leaders(path, options):
    if len(path) != 7 or set(path) - set("ABC-"):
        raise ValueError("Invalid fixture")
    if "-" in path:
        return set()
    counts = Counter(options[i, c] for i, c in enumerate(path, 1))
    return {k for k, v in counts.items() if v == max(counts.values())}


def brier(path, rule):
    if len(path) != 7 or set(path) - set("ABC"):
        raise ValueError("Complete patterns only")
    return fmean(sum((rule[i, c] - (c == picked))**2 for c in "ABC")
                 for i, picked in enumerate(path, 1))


def estimate(values):
    # Each element represents one whole case, including for paired differences.
    if not values:
        return None
    rng = Random(310)
    means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(2000))
    return dict(n=len(values), mean=round(fmean(values), 6),
                bootstrap95=[round(means[49], 6), round(means[1949], 6)])


def comparison(pairs):
    counts = Counter()
    for matched, choice in pairs:
        if matched not in ("A","B") or choice not in ("A","B","both","neither","skip"):
            raise ValueError("Invalid comparison")
        result = ("match" if matched == choice else "alternative") if choice in ("A","B") else choice
        counts[result] += 1
    n = len(pairs)
    missing = counts["skip"]
    valid = n - missing
    outcomes = {"match": 1, "alternative": -1, "both": 0, "neither": 0}
    scores = [value for key, value in outcomes.items() for _ in range(counts[key])]
    return dict(assigned=n, skipped=missing, counts=dict(counts),
                shares={key: round(counts[key]/valid, 6) for key in outcomes} if valid else None,
                matched_advantage=estimate(scores),
                missing_bounds=[round((sum(scores)+d*missing)/n, 6) for d in (-1,1)] if n else None)


def repeat_summary(options):
    pairs = [(row[0], again) for row, again in zip(EXAMPLES, REPEATS)
             if again and leaders(again, options)]
    def agreement(x, y):
        a, b = leaders(x, options), leaders(y, options)
        return (sum(u == v for u, v in zip(x,y))/7, len(a & b)/len(a | b))
    # Averaging across all distinct off-diagonal pairs gives the expected
    # agreement under a random re-pairing with no self-match.
    actual = [agreement(x,y) for x,y in pairs]
    other = [agreement(pairs[i][0], pairs[j][1]) for i,j in permutations(range(len(pairs)),2)]
    unique = [(leaders(x,options), leaders(y,options)) for x,y in pairs
              if len(leaders(x,options)) == len(leaders(y,options)) == 1]
    return dict(offered=len(REPEATS), missing=REPEATS.count(None), complete=len(pairs),
                incomplete=sum(bool(x) and "-" in x for x in REPEATS),
                item_agreement=estimate([v[0] for v in actual]),
                lead_set_overlap=estimate([v[1] for v in actual]),
                unique_both_agreement=estimate([a==b for a,b in unique]),
                re_paired_item=round(fmean(v[0] for v in other),6),
                re_paired_overlap=round(fmean(v[1] for v in other),6))


def run():
    options, rules, ties = forecasts()
    first = [r for r in EXAMPLES if not r[1]]
    complete = [r for r in first if leaders(r[0],options)]
    eligible = [r for r in complete if len(leaders(r[0],options)) == 1]
    if any((r in eligible) != (r[2] is not None) for r in EXAMPLES):
        raise ValueError("Assignment outside eligible sample")
    tie_rate = 1-len(eligible)/len(complete)
    metrics = {}
    for key, rule in rules.items():
        scores = [brier(r[0], rule) for r in complete]
        delta = [s-brier(r[0], rules["uniform_exact"]) for s,r in zip(scores,complete)]
        metrics[key] = dict(mean_brier=round(fmean(scores),6), paired_minus_uniform=estimate(delta),
                            predicted_tie=round(ties[key],6), tie_gap=round(tie_rate-ties[key],6))
    return dict(scope="INVENTED EXAMPLES ONLY. NO HUMAN DATA.", total=len(EXAMPLES),
                prior_exposure=len(EXAMPLES)-len(first), skipped_item=len(first)-len(complete),
                complete=len(complete), lead_ties=len(complete)-len(eligible),
                primary=comparison([(r[2],r[3]) for r in eligible]),
                rules=metrics, repeats=repeat_summary(options))


if __name__ == "__main__":
    if len(sys.argv)!=1:
        raise SystemExit("Fixed synthetic rehearsal accepts no arguments.")
    print(json.dumps(run(), indent=2, sort_keys=True))
