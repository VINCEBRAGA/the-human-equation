"""Structural GitHub beta release checks (not empirical scientific validation)."""
from pathlib import Path
import csv, json, sqlite3, zipfile
p=Path(__file__).resolve().parent
assert (p/'01-core-framework/README.md').read_text().lstrip('# ').startswith('The Human Equation (THE)')
import subprocess
if (p/'.git').exists():
    assert not subprocess.check_output(['git','ls-files','science-v4/life.sqlite'],cwd=p)

assert len(list(csv.DictReader((p/'science-v4/people.csv').open()))) == 1000
assert len(list(csv.DictReader((p/'editorial/review.csv').open()))) == 52
assert len(__import__('re').findall(r'^## Week \d+ \u2014', (p/'editorial/posts.md').read_text(), __import__('re').MULTILINE)) == 52
assert len(list(csv.DictReader((p/'research/combined/results.csv').open()))) == 60
assert len(list(csv.DictReader((p/'research/population/results.csv').open()))) == 60
for entry in (p/'SHA256SUMS').read_text().splitlines():
    digest, name = entry.split('  ', 1)
    if __import__('hashlib').sha256((p/name).read_bytes()).hexdigest()!=digest:
        raise ValueError('Checksum mismatch: '+name)
for d in ['dashboard','research','editorial','science-integrated','science-v4','science-v5']:
 assert (p/d).is_dir()
for doc in ['LICENSE','DATA-LICENSE.md','BRAND-RIGHTS.md','SCIENTIFIC-LIMITATIONS.md','CITATION.cff']:
 assert (p/doc).exists()
import gzip, hashlib
db = p/'science-v5/extensions.sqlite'
expected = '202b39ffce74cee203431121ead8f41197e7c30ac2ee6a48c5254d9951412854'
if not db.exists():
    with gzip.open(str(db)+'.gz') as source:
        data = source.read(12730369)
    if hashlib.sha256(data).hexdigest() != '202b39ffce74cee203431121ead8f41197e7c30ac2ee6a48c5254d9951412854':
        raise ValueError('Extensions database checksum mismatch')
    with db.open('xb') as out:
        out.write(data)
if hashlib.sha256(db.read_bytes()).hexdigest()!=expected:
    raise ValueError('Unexpected V5 input')
con=sqlite3.connect(str(db))
assert con.execute('pragma integrity_check').fetchone()[0] == 'ok'
con.close()
con=sqlite3.connect(str(p/'human-equation-release/research_index.sqlite'))
assert con.execute('pragma integrity_check').fetchone()[0] == 'ok'
con.close()
print('PASS: publication structure, scoped rights, dataset, 52 editorial rows, 60 stress rows, tracked history exclusion, two SQLite integrity checks.')
