"""Check pinned data, cards and approved copy. Run from the repository root with the Prototype 09 commit available."""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import struct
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
assert len(cards) == len(set(cards)) == 28
for card in cards:
    png = base64.b64decode(card)
    assert png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', png[16:24]) == (1080, 1350)
app = (beta/'app.js').read_text()
blob = Path('dashboard/observations.json').read_bytes()
assert app.count(hashlib.sha1(b'blob %d\0' % len(blob) + blob).hexdigest()) == 1
page = (beta/'index.html').read_text()
for phrase in ['One life.<br>A thousand <em>possibilities.</em>', 'Explore your possibilities', 'Explore, reflect and discover. Not a prediction of your future.']:
    assert phrase in page, phrase
assert page.index('brand.js') < page.index('app.js')
print('52 experiments, 1,000 rows, original CSV, 28 brand cards and approved copy verified.')
