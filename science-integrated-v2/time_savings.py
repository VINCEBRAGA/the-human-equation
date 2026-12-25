"""Separate potential and released work time without changing the archived v2 runs."""
import gzip
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
spec = importlib.util.spec_from_file_location("integrated_v2", HERE / "run.py")
v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2)
# Replace just the numerator of the diagnostic, after the outage mask is applied.
REALIZED = [("active[m_,0]/hours[m_,0]", "released[m_,0]/hours[m_,0]")]


def measure(population, root, scale, fixes, seeds, label):
    config = [*fixes, *v2.fix3(scale)]
    potential = v2.model(root, config, seeds)
    realized = v2.model(root, [*config, *REALIZED], seeds)
    np.testing.assert_array_equal(potential["u"], realized["u"])
    assert 0 <= realized["saving"] <= potential["saving"] <= 1
    gap = realized["u"][:, 4] - realized["u"][:, 0]
    return dict(population=population, scenario=label, scale=scale,
                potential_pct=100 * potential["saving"], realized_pct=100 * realized["saving"],
                adaptive_minus_human_points=gap.mean())


def main():
    reference = pd.read_csv(HERE / "results.csv").query("version == 'all fixes (v2)'").set_index("population")
    fixes = [*v2.FIX1, *v2.FIX2]
    population = "Original 1,000"
    seeds = (2034, 2035, 2036)
    rows = [measure(population, ROOT, float(reference.loc[population, "savings_scale"]),
                    fixes, seeds, "archived v2")]
    scale = v2.calibrate(ROOT, [*fixes, *REALIZED])
    rows.append(measure(population, ROOT, scale, fixes, seeds, "target realized 5.4%"))
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        us = ROOT / "science-us-v1"
        for folder in ("science-v4", "science-v5"):
            (root / folder).mkdir()
        for name in ("people.csv", "relationships.csv"):
            (root / "science-v4" / name).write_bytes((us / name).read_bytes())
        (root / "science-v5/extensions.sqlite").write_bytes(gzip.decompress((us / "us_population.sqlite.gz").read_bytes()))
        mask = "((age>=67)&(p.age.values<67)&(p.employed.values==1))"
        us_fixes = [("np.where(age>=67,.65,1)", f"np.where({mask},.65,1)"),
                    ("np.where(age>=67,.5,1)", f"np.where({mask},.5,1)"),
                    ("shock[row[1]-1,ix[row[0]]]=row[2]", "shock[row[1]-1,ix[row[0]]]=max(shock[row[1]-1,ix[row[0]]],row[2])"),
                    ("inc*(.85+.12*p.care.values)", "inc*p.spend_ratio.values")]
        rows.append(measure("US", root, float(reference.loc["US", "savings_scale"]),
                            [*us_fixes, *v2.FIX1], (2034,), "archived v2"))
    for row in (rows[0], rows[2]):
        ref = reference.loc[row["population"]]
        np.testing.assert_allclose([row["potential_pct"], row["adaptive_minus_human_points"]],
                                   [ref.net_work_saving_pct, ref.Adaptive], rtol=0, atol=1e-6)
    pd.DataFrame(rows).to_csv(HERE / "time_savings.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
