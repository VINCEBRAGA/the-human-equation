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
assert logic.replace(original, '').replace('prototype 09', 'prototype 10').strip() == (beta/'app.js').read_text().strip()
print('52 experiments, 1,000 rows, original CSV, 28 cards and application logic verified.')
