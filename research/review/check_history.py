"""Check that this working copy preserves every decision in a trusted base."""
import json
from pathlib import Path
import subprocess
import sys
from register import build, load, unique

ROOT = Path(__file__).resolve().parents[2]
NAME = 'research/review/register.json'


def check(old, new):
    if set(old) != set(new):
        raise ValueError('Experiment histories must be preserved')
    for key, history in old.items():
        if new[key][:len(history)] != history:
            raise ValueError(f'History rewritten for experiment {key}')


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Pass a trusted base commit containing the register')
    revision = subprocess.check_output(
        ['git','rev-parse','--verify','--end-of-options',sys.argv[1]+'^{commit}'],
        cwd=ROOT,text=True).strip()
    baseline = subprocess.check_output(['git','show',revision+':'+NAME],cwd=ROOT)
    build(ROOT)
    check(json.loads(baseline,object_pairs_hook=unique),load(ROOT/NAME))
    print('Prior review histories preserved')
