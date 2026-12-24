"""Run from the repository root with the Prototype 09 commit available."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

source = subprocess.check_output([
    'git', 'show', 'bf709b1d7c050a1827673e62feb3be06d34249a9:beta/index.html'
])
assert hashlib.sha256(source).hexdigest() == '4fa2ca8aa3905fc3666f7dc98281c97f492834f823616bab80f38a594dc8ad81'
old = source.decode()
beta = Path('beta')
original = re.search(r'^const embeddedObservations=.*$', old, re.M)[0]
observations, rest = original.split(', populationRows=')
rows, population = rest.split(', populationCSV=')
datasets = {}
for name, assignment in [('observations', observations), ('people', 'const populationRows='+rows),
                         ('population', 'const populationCSV='+population[:-1])]:
    current = (beta/'data'/f'{name}.js').read_bytes()
    before = hashlib.sha256((assignment+';\n').encode()).hexdigest()
    # Observations were corrected after Prototype 09 (experiments 34 and 51); compared with the repository below.
    if name != 'observations':
        assert before == hashlib.sha256(current).hexdigest(), name
    print(name, before)
    datasets[name] = json.loads(current.decode().split('=', 1)[1].strip()[:-1])

assert datasets['observations'] == json.loads(Path('dashboard/observations.json').read_text())
assert set(datasets['observations']) == set(map(str, range(1, 53)))
assert datasets['population'].encode() == Path('science-v4/people.csv').read_bytes()
assert len(datasets['people']) == 1000
assert datasets['people'] == list(csv.DictReader(io.StringIO(datasets['population'])))
cards = []
for chunk in sorted((beta/'assets').glob('cards-*.js')):
    cards.extend(json.loads(chunk.read_text().split('push(...')[1].strip()[:-2]))
assert len(cards) == 28
assert cards == re.findall(r'src="data:image/png;base64,([^"]+)"', old)
assert cards == json.loads(re.search(r'const artFiles=(.*)', old)[1].replace('&quot;', '"'))
logic = old.split('<script>')[1].split('</script>')[0]
app = (beta/'app.js').read_text()
blob = Path('dashboard/observations.json').read_bytes()
assert app.count(hashlib.sha1(b'blob %d\0' % len(blob) + blob).hexdigest()) == 2
expected = logic.replace(original, '')
for before, after in [
    ('6eaa165baa27bdfb9a86b15437bf0db348625f55', '4c61c57a7b4cc793161a8345a5cb203aba79a592'),
    ('Absolute and comparative advantage proxies', 'Who scored higher on both skill proxies?'),
    ('Which policy maximizes simulated endpoint utility', 'How many modes minimized time across four activities?'),
    ('Does relative advantage matter?', 'Who scores higher on both tasks?'),
    ('Should you mix AI approaches?', 'Would you use one tool for everything?'),
]:
    assert before in expected, before
    expected = expected.replace(before, after)
title = re.compile(r"document\.title=.*?;window\.scrollTo")
assert title.sub('', expected, count=1).strip() == title.sub('', app, count=1).strip()
print('52 experiments, 1,000 rows, original CSV, 28 cards and application logic verified.')
