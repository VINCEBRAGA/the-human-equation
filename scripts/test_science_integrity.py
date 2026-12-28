"""Regression checks for the science corrections. Run after publication_verify.py."""
import csv
import hashlib
import importlib.util
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def check_fee():
    scenarios = module('scenarios', 'science-evidence/scenarios.py')
    # Check every possible combination of four activities against the actual replacement.
    ns = dict(np=np, choice=scenarios.v3.PLANS)
    exec(scenarios.FLAT[1][1], ns)
    np.testing.assert_array_equal(ns['fee'], np.r_[0., np.full(255, 20.)])
    fees = pd.read_csv(ROOT / 'science-evidence/data/scenario.csv')
    flat = fees[fees.scenario.str.startswith('flat fee')].set_index('scenario')
    assert len(flat) == 2
    assert flat.loc['flat fee of $20 a month', 'Adaptive'] == .2998
    assert flat.loc['flat fee of $20 a month', 'AI-Enabled'] == -.0229
    assert flat.loc['flat fee and all saved work time goes back to work', 'Adaptive'] == -.2817


def check_plans():
    v3 = module('plans', 'science-integrated-v3/run.py')
    estimates = np.zeros((256, 3))
    estimates[3] = [.009, 1., 2.]
    estimates[5] = [0., .994, 1.98]
    best = v3.select_plans(estimates)
    # Two mode-1 choices have a smaller code sum than one mode-3 choice.
    np.testing.assert_array_equal(best, v3.PLANS[[0, 5, 3]])
    np.testing.assert_allclose(v3.planning_gains(estimates, best), [2.994/3, 3.009/3])
    for file, count in [('original', 6), ('us', 2)]:
        data = pd.read_csv(ROOT / f'science-integrated-v3/results-{file}.csv')
        selected = data.policy == 'Best plan'
        assert selected.sum() == count
        for col in ('gain_expected_when_planning', 'max_candidate_gain'):
            assert data[col].notna().equals(selected)
        diff = data.max_candidate_gain - data.gain_expected_when_planning
        assert diff[selected].between(0, v3.TIE + 1e-6).all()


def check_model():
    times = pd.read_csv(ROOT / 'science-integrated-v2/time_savings.csv')
    assert len(times) == 3 and (times.potential_pct >= times.realized_pct).all()
    np.testing.assert_allclose(times.realized_pct, [5.183878, 5.401108, 5.182638], atol=1e-6)
    v2 = module('model', 'science-integrated-v2/run.py')
    x = v2.model(ROOT)['x']
    cap = x[:, 0, :, 1] == 1
    assert cap.sum() == 1278 and (cap & (x[:, 4, :, 1] < 1)).sum() == 282
    with sqlite3.connect((ROOT / 'science-evidence/evidence.sqlite').as_uri() + '?mode=ro', uri=True) as db:
        formula = db.execute("SELECT formula FROM equation WHERE equation_id='C06'").fetchone()[0]
        assert 'max(m, 0)' in formula
        assert db.execute("SELECT count(*) FROM claim WHERE approved='no'").fetchone()[0] == 52


def check_sources():
    data = (ROOT / 'dashboard/observations.json').read_bytes()
    assert (ROOT / 'beta/data/observations.json').read_bytes() == data
    assert hashlib.sha256(data).hexdigest() in (ROOT / 'beta/app.js').read_text()
    assert len(data) == 205375
    html = (ROOT / 'beta/index.html').read_text()
    assert '/4dedbf878540485a518cbc83c8ad28e9377a1c26/dashboard/observations.json' in html
    assert 'Withdrawn as a research finding.' in html and '1,535 of 3,000' in html
    with (ROOT / 'research/experiment_register.csv').open() as stream:
        records = list(csv.DictReader(stream))
    assert len(records) == 52 and all(r['publication_approved'] == 'False' for r in records)


if __name__ == '__main__':
    check_fee()
    check_plans()
    check_model()
    check_sources()
    print('PASS: subscription, planning, savings, money, source file and public notes')
