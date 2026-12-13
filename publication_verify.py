"""Validate beta repository structure. This is NOT empirical scientific approval."""
from pathlib import Path
import csv, json, sqlite3, re, subprocess
p=Path(__file__).resolve().parent
assert 'The Human Equation (THE)' in (p/'01-core-framework/README.md').read_text().splitlines()[0]
assert not list(p.rglob('*.mp4')), 'video is excluded from this release'
people=list(csv.DictReader((p/'science-v4/people.csv').open()))
assert len(people)==1000 and len({v['person_id'] for v in people})==1000
edges=list(csv.DictReader((p/'science-v4/relationships.csv').open()))
ids={v['person_id'] for v in people}
assert edges and all(x['person_a'] in ids and x['person_b'] in ids and x['person_a']!=x['person_b'] for x in edges)
assert len(list(csv.DictReader((p/'editorial/review.csv').open())))==52
assert sum(line.startswith('## Week ') for line in (p/'editorial/posts.md').read_text().splitlines())==52
assert len(list(csv.DictReader((p/'human-equation-release/experiment_register.csv').open())))==52
assert len(list(csv.DictReader((p/'human-equation-release/metrics.csv').open())))==175
assert len(list(csv.DictReader((p/'research/combined/results.csv').open())))==60
assert len(list(csv.DictReader((p/'research/population/results.csv').open())))==60
assert len(list(csv.DictReader((p/'science-release/quality_gate.csv').open())))==52
for path in ['LICENSE','DATA-LICENSE.md','BRAND-RIGHTS.md','SCIENTIFIC-LIMITATIONS.md','CITATION.cff','dashboard/index.html','dashboard/assemble.py','science-v4/build.py','science-v5/extend.py','science-integrated/run.py']:
 assert (p/path).is_file(), f'Missing: {path}'
# GitHub's file-size limit applies to tracked objects, not large generated databases.
try:
 tracked=subprocess.check_output(['git','ls-files','-z'],cwd=p).split(bytes([0]))
 assert all((p/Path(x.decode())).stat().st_size<=100_000_000 for x in tracked if x), 'Git-tracked file exceeds 100 MB'
except FileNotFoundError:
 print('WARN: Git not available; tracked-file size verification skipped')
for path in ['science-v4/life.sqlite','science-v5/extensions.sqlite','human-equation-release/research_index.sqlite']:
 f=p/path
 if f.exists():
  with sqlite3.connect(f) as db: assert db.execute('pragma integrity_check').fetchone()[0]=='ok',path
 else: print(f'NOT VERIFIED IN THIS RUN: {path} is absent; run the scientific regeneration pipeline.')
print('PASS: repository structure, 1,000 synthetic people, 52 editorial drafts, 175 registered metrics, scoped licenses and dashboard assembly. No empirical validation is claimed.')
