"""Structural GitHub beta release checks (not empirical scientific validation)."""
from pathlib import Path
import csv, json, sqlite3, re, math
p=Path(__file__).resolve().parent
assert (p/'01-core-framework/README.md').read_text().startswith('The Human Equation (THE)')
assert not (p/'science-v4/life.sqlite').exists(), 'large generated DB must be excluded from git'
video = set(".mp4 .mov .avi .mkv .webm .m4v .mpeg .mpg .wmv .flv .ogv .3gp .m2ts".split())
for f in p.rglob('*'):
    if '.git' in f.relative_to(p).parts or not f.is_file():
        continue
    assert f.suffix.lower() not in video, f
    assert f.stat().st_size <= 100_000_000, f

def rows(name):
    with (p/name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

people = rows('science-v4/people.csv')
ids = {r['person_id'] for r in people}
assert len(ids) == len(people) == 1000 and '' not in ids
for row in people:
    for prefix, total in [('hours_', 24), ('weight_', 1)]:
        values = [float(v) for key, v in row.items() if key.startswith(prefix)]
        assert len(values) == 7 and min(values) >= 0 and math.isclose(sum(values), total), row['person_id']

pairs = set()
for edge in rows('science-v4/relationships.csv'):
    pair = tuple(sorted((edge['person_a'], edge['person_b'])))
    assert pair[0] != pair[1] and ids.issuperset(pair) and pair not in pairs, pair
    pairs.add(pair)
assert len(pairs) == 7489
print('PASS: population, time budgets, priority weights and relationship network')
weeks = list(range(1, 53))
for name in ['research/experiment_register.csv', 'editorial/review.csv']:
    assert sorted(int(r['week']) for r in rows(name)) == weeks, name
metrics = rows('research/metrics.csv')
assert sorted({int(r['week']) for r in metrics}) == weeks
assert all(math.isfinite(float(r['value'])) for r in metrics)
posts = (p/'editorial/posts.md').read_text(encoding='utf-8')
assert list(map(int, re.findall(r'^## Week (\d+) —', posts, re.M))) == weeks
print('PASS: experiment register, finite metrics and draft coverage for weeks 1–52')

required = [
    'science-v4/build.py', 'science-v5/extend.py', 'science-execution/run.py',
    'science-integrated/run.py', 'science-integrated/annual.csv',
    'science-integrated/endpoints.csv', 'science-v5/extensions.sqlite',
    'human-equation-release/research_index.sqlite', 'dashboard/index.html'
]
missing = [name for name in required if not (p/name).is_file()]
if missing:
    raise SystemExit('Missing release inputs or build outputs:\n  ' + '\n  '.join(missing))
html = (p/'dashboard/index.html').read_text(encoding='utf-8')
assert html.strip() and '__DATA__' not in html and '__OBS__' not in html, 'Dashboard build incomplete'
assert len(list(csv.DictReader((p/'research/combined/results.csv').open()))) == 60
assert len(list(csv.DictReader((p/'research/population/results.csv').open()))) == 60

for d in ['dashboard','research','editorial','science-integrated','science-v4','science-v5']:
 assert (p/d).is_dir()
for doc in ['LICENSE','DATA-LICENSE.md','BRAND-RIGHTS.md','SCIENTIFIC-LIMITATIONS.md','CITATION.cff']:
 assert (p/doc).exists()
con=sqlite3.connect((p/'science-v5/extensions.sqlite').as_uri() + '?mode=ro', uri=True)
assert con.execute('pragma integrity_check').fetchone()[0] == 'ok'
con.close()
con=sqlite3.connect((p/'human-equation-release/research_index.sqlite').as_uri() + '?mode=ro', uri=True)
assert con.execute('pragma integrity_check').fetchone()[0] == 'ok'
con.close()
print('PASS: publication structure, scoped rights, dataset, 52 editorial rows, 60 stress rows, no large file/video, two SQLite integrity checks.')
