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
# The import control accepts only this exact reviewed file.
assert app.count(hashlib.sha256(blob).hexdigest()) == 1 and str(len(blob)) in app
profiles = json.loads(re.search(r'heProfiles = (\[.*?\n\]);', (beta/'profiles-data.js').read_text(), re.S)[1])
assert len(profiles) == 28 == len({p['name'] for p in profiles}) and [len(p['picks']) for p in profiles] == [1]*7 + [2]*21
for p in profiles:
    for field in ['name', 'quote', 'story', 'notice', 'step', 'ai', 'caption']:
        assert p[field].strip(), (p['name'], field)
page = (beta/'index.html').read_text()
for phrase in ['One life.<br>A thousand <em>possibilities.</em>', 'Explore your possibilities', 'Explore, reflect and discover. Not a prediction of your future.']:
    assert phrase in page, phrase
assert page.index('brand.js') < page.index('app.js')
# One release number on every script and stylesheet, so a returning visitor never mixes old and new files. Raise it with each release.
assets = re.findall(r'(?:src|href)=(?:&quot;|")([a-z0-9/_-]+\.(?:js|css))(\?v=\d+)?', page)
assert len(assets) == 18 and len({v for _, v in assets}) == 1 and assets[0][1], assets
print('52 experiments, 1,000 rows, original CSV, 28 brand cards, 28 complete profiles and approved copy verified.')
