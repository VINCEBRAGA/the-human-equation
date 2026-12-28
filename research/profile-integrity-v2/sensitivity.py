"""Offline, exhaustive comparison of two seven-question designs. Standard library only."""
import argparse
import ast
import hashlib
import json
import re
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1] / 'beta'
REPORT = HERE / 'sensitivity.md'
# Frozen IDs in A, B, C order from beta/profile.js at fcc8ff4.
BASE = ((0, 1, 3), (2, 4, 1), (5, 3, 2), (4, 6, 3), (6, 0, 5), (1, 5, 6), (0, 2, 4))
BASE_SHA256 = 'd3aac25a527b33187d894a5105952e76fb842aaf65d2c68b0815be50633321e3'
NAMES = ('Connection', 'Money', 'Freedom', 'Growth', 'Wellbeing', 'Contribution', 'Meaning')
DIMS = range(7)
PAIRS = set(combinations(DIMS, 2))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_questions(path):
    """Read the literal array, without running the app or trusting its tally logic."""
    src = path.read_text(encoding='utf-8')
    match = re.search(r'const\s+questions\s*=\s*(\[.*?\])\s*;?\s*const\s+logo\b', src, re.S)
    require(match, 'The question format changed. Review the parser.')
    rows = ast.literal_eval(match.group(1))
    return tuple(tuple(option[0] for option in row[1:]) for row in rows)


def check_catalog():
    src = (SITE / 'profiles-data.js').read_text(encoding='utf-8')
    cards = json.JSONDecoder().raw_decode(src.split('const heProfiles', 1)[1].split('=', 1)[1].lstrip())[0]
    expected = [(i,) for i in DIMS] + sorted(PAIRS)
    require([tuple(sorted(NAMES.index(n) for n in c['picks'])) for c in cards] == expected,
            'Card identities or pair ordering changed')
    require(len(set(c['name'] for c in cards)) == 28, 'Expected 28 distinct cards')


def analyze(design):
    require(len(design) == 7 and all(len(r) == len(set(r)) == 3 for r in design),
            'Each of seven questions must offer three distinct choices')
    require(Counter(i for row in design for i in row) == Counter({i: 3 for i in DIMS}),
            'Expected three opportunities per dimension')
    stats, ties, solo, eligible = Counter(), Counter(), Counter(), Counter()
    offered = Counter(p for row in design for p in combinations(sorted(row), 2))
    stats['pairs'] = len(offered)
    stats['position'] = sum(all(col.count(i) == 1 for col in zip(*design)) for i in DIMS)
    states = {}
    orders = set()
    for path in product(range(3), repeat=7):
        scores = Counter(row[k] for row, k in zip(design, path))
        def best(exclude=None):
            high = max(scores[i] for i in DIMS if i != exclude)
            return frozenset(i for i in DIMS if i != exclude and scores[i] == high)
        leads = best()
        if len(leads) == 1:
            solo.update(leads)
        runners = {i: best(i) for i in leads}
        sizes = {len(js) for js in runners.values()}
        require(len(sizes) == 1, 'Runner count must be invariant under a tied lead')
        n = sizes.pop()
        ties[len(leads), n] += 1
        stats['lead tie'] += len(leads) > 1
        stats['runner tie'] += n > 1
        stats['pending'] += len(leads) if n > 1 else 0
        choices = {(i, j) for i, js in runners.items() for j in js}
        orders.update(choices)
        stats['resolved'] += len(choices)
        blends = frozenset(tuple(sorted(p)) for p in choices)
        eligible.update(blends)
        states[path] = (leads, blends)
    stats['total'] = stats['resolved'] + stats['pending']
    stats['solo'] = len(solo)
    stats['blend'] = len(eligible)
    stats['order'] = len(orders)
    # Count an undirected edge only from its lower letter to its higher letter.
    for path, state in states.items():
        for k, old in enumerate(path):
            for new in range(old + 1, 3):
                other = states[path[:k] + (new,) + path[k + 1:]]
                stats['edges'] += 1
                for label, a, b in zip(('lead', 'blend'), state, other):
                    stats[label + ' changed'] += a != b
                    stats[label + ' disjoint'] += a.isdisjoint(b)
    require(sum(ties.values()) == 2187 and stats['edges'] == 15309, 'Incomplete enumeration')
    require(set(solo) == set(DIMS) and set(eligible) == PAIRS and len(orders) == 42,
            'One or more cards or lead orders are unreachable')
    return stats, ties, solo, eligible


def generate():
    check_catalog()
    current = read_questions(SITE / 'profile.js')
    expected = [list(q) for q in BASE]
    expected[1][1], expected[5][2] = expected[5][2], expected[1][1]
    require(list(map(set, current)) == list(map(set, expected)), 'Unexpected dimension assignments')
    designs = (BASE, current)
    results = list(map(analyze, designs))
    require(results[1][0]['pairs'] == 21, 'A pair is missing')
    require(current == ((3, 1, 0), (6, 2, 1), (5, 3, 2), (4, 6, 3), (0, 5, 6), (1, 4, 5), (2, 0, 4)),
            'Review changes to the revised option order')
    require(results[1][0]['position'] == 7, 'Every dimension should appear once at A, B and C')
    require(tuple(row['ABC'.index(c)] for row, c in zip(current, 'BCAAAAA')) == (1, 1, 5, 4, 0, 1, 2),
            'BCAAAAA changed its baseline profile')
    require([r[0]['total'] for r in results] == [9309, 9261], 'Recheck rendered states')
    lines = ['# Seven choices and the effect of changing one answer', '',
             '**Draft · Structural check only**', '',
             'Every pair appears together once in the revision. The number of paths with a tied lead stays at 1,200 of 2,187. '
             'One edit can still replace every candidate for the lead. The results give no basis to promise a more stable individual reading.', '',
             '## What changed', '',
             'For the new job, Meaning replaces Wellbeing. At the weekend event, Wellbeing replaces Meaning, and the Money answer is reworded. '
             'The original repeated Freedom with Wellbeing and Contribution with Meaning. '
             'It omitted Freedom with Meaning and Wellbeing with Contribution. Each dimension still appears three times.', '']

    def table(label, rows):
        lines.extend([f'| {label} | Original | Revision |', '|---|---:|---:|'])
        for name, left, right in rows:
            lines.append(f'| {name} | {left} | {right} |')
        lines.append('')

    def stats_table(label, fields, rate=False):
        def cell(n):
            return f'{n:,} ({n/15309:.1%})' if rate else f'{n:,}'
        table(label, [(name, *(cell(r[0][key]) for r in results)) for key, name in fields])

    table('Choices in A, B, C order', [(f'Q{i + 1}', *(', '.join(NAMES[k] for k in q[i]) for q in designs)) for i in DIMS])
    stats_table('Coverage', [('pairs', 'Distinct pairs offered together'), ('position', 'Dimensions offered once in each letter position'),
                             ('solo', 'Reachable solo leads'), ('blend', 'Reachable blends'), ('order', 'Reachable lead and companion orders')])
    lines.extend(['The revised A, B and C columns each contain every dimension once. Repeating any single letter now gives a seven-way tie. Balanced placement does not establish equivalent wording, difficulty or appeal. Actual position effects remain untested.', '',
                  '## How often the answers leave a choice open', '',
                  'Each of the 3⁷ possible answer strings counts once. Give one point per answer. Keep every highest-scoring dimension as a possible lead. '
                  'Set aside that lead and keep every remaining maximum as a possible companion. Choosing among ties adds no points.', ''])
    table('Possible leads × companions per lead', [(f'{a} × {b}', *(r[1][a,b] for r in results)) for a,b in sorted(set(results[0][1]) | set(results[1][1]))])
    stats_table('Paths and result states', [('lead tie', 'Paths with a lead tie'), ('runner tie', 'Paths with a companion tie'),
                ('pending', 'Pending states after selecting a lead'), ('resolved', 'Resolved states with both selections'),
                ('total', 'Total result states')])
    lines.extend(['The two tie counts overlap on 276 paths in each design, including all three-way and seven-way lead ties. A pending state counts once per path and eligible lead when several companions remain. '
                  'A resolved state counts each path and ordered pair once. For example, a seven-way tie has seven pending and 42 resolved states. '
                  'These are possible outputs of the scoring rules. This script does not exercise the interface.', '',
                  'As a regression check, the answer string `BCAAAAA` retains Money as the sole lead with three points. Connection is one of four tied companions.', ''])
    table('Paths with a sole lead', [(name, *(r[2][i] for r in results)) for i, name in enumerate(NAMES)])
    table('Paths allowing each blend in either order', [(NAMES[i]+' + '+NAMES[j], *(r[3][i,j] for r in results)) for i,j in sorted(PAIRS)])
    lines.extend(['A path can allow several blends. Each pair counts once on that path even when either member can lead.', '',
                  '## Changing one answer', '',
                  'For each string, replace one letter with either alternative at each of seven positions. '
                  'Count each comparison once in either direction, giving 2,187 × 7 × 2 ÷ 2 = 15,309 comparisons. '
                  'A set can change while keeping at least one option. Disjoint sets share no option, so the result must change regardless of tie choices.', ''])
    stats_table('Single-answer comparisons', [('lead changed', 'Different sets of eligible leads'), ('lead disjoint', 'No common lead'),
                                              ('blend changed', 'Different sets of eligible blends'), ('blend disjoint', 'No common blend')], True)
    lines.extend(['The revision has fewer set changes overall but more cases with no common option. '
                  'The counts weight every path and edit equally. They do not estimate visitor frequencies, test–retest reliability, motives or predictive validity. '
                  'Changing which alternative appears in a question also changes what its letter means. Do not treat matching letter strings as repeated observations of a person.', '',
                  '## Reproduction', '',
                  'From the repository root, run `python3 research/profile-integrity-v2/sensitivity.py` to verify this report. '
                  'Use `--write` to regenerate it. The script reads the current question and card arrays and uses a frozen original matrix from `fcc8ff4`. '
                  'For an additional original-file check, pass `--baseline PATH` to a byte-for-byte copy of that revision’s `beta/profile.js`.', '',
                  f'Original file SHA-256 `{BASE_SHA256}`.', ''])
    return '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, help='Optional original profile.js')
    parser.add_argument('--write', action='store_true', help='Regenerate sensitivity.md')
    args = parser.parse_args()
    if args.baseline:
        require(hashlib.sha256(args.baseline.read_bytes()).hexdigest() == BASE_SHA256, 'Unexpected baseline bytes')
        require(read_questions(args.baseline) == BASE, 'Baseline matrix mismatch')
    report = generate()
    if args.write:
        REPORT.write_bytes(report.encode('utf-8'))
    require(REPORT.read_text(encoding='utf-8') == report, 'Generated report differs')
    print('PASS: both designs, 2,187 paths and 15,309 single-answer comparisons per design.')
