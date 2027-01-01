"""Resolve human decisions without ever writing the source register."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

IDS = {str(i) for i in range(1,53)}
FIELDS = {'role','decision','person','utc','evidence','digest','reason'}
RELEASE_APPROVER = 'vincebraga'
SHARED = [
    'science-v4/people.csv','science-v4/relationships.csv','science-v4/build.py',
    'science-v5/extensions.sqlite.gz','science-v5/extend.py',
    'science-execution/run.py','science-validation/validate.py',
    *[f'science-batch{i}/run.py' for i in (3,4,5)],
    'science-corrections/run.py','science-corrections2/run.py',
    'science-integrated/run.py','science-integrated/endpoints.csv',
    'science-integrated/annual.csv','science-integrated/checks.csv',
    'research/combined/results.csv','research/stress/results.csv',
    'research/robustness.csv','research/assumptions.csv',
    'research/review/analyze.py','research/review/register.py',
    'science-release/audit.py','human-equation-release/build_release.py',
    'dashboard/template.html','dashboard/build.py','beta/app.js',
    'science-integrated-v2/results.csv','science-integrated-v2/run.py'
]
SUPPORT = ['results.json','seeds-36.csv','seeds-40.csv','seeds-52.csv']
SOURCES = ['science-execution/results.csv','science-validation/validation_results.csv',
           *[f'science-batch{i}/results.csv' for i in (3,4,5)],
           'science-corrections/results.csv','science-corrections2/results.csv']


def unique(items):
    result = dict(items)
    if len(result)!=len(items):
        raise ValueError('Duplicate key in review file')
    return result


def load(path):
    return json.loads(path.read_text(encoding='utf8'),object_pairs_hook=unique)


def resolve(history, digest, now):
    if type(history) is not list:
        raise ValueError('Each history must be a list')
    last = None
    state = 'pending'
    scientist = None
    current = None
    for item in history:
        if (type(item) is not dict or set(item)!=FIELDS or
            not all(type(x) is str and x.strip()==x and x for x in item.values())):
            raise ValueError('Incomplete decision')
        role, person, decision = item['role'], item['person'].casefold(), item['decision']
        if role not in ('scientist','release_approver') or decision not in ('approve','hold','revoke'):
            raise ValueError('Unknown role or disposition')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,38}',person) or (role=='release_approver')!=(person==RELEASE_APPROVER):
            raise ValueError('The independent reviewer and release approver must be distinct')
        if not re.fullmatch('[0-9a-f]{64}',item['digest']) or not re.fullmatch(r'https://[^\s/]+/\S+',item['evidence']):
            raise ValueError('Evidence URL and reviewed SHA-256 are required')
        stamp = datetime.strptime(item['utc'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
        if (last and stamp<=last) or stamp>now:
            raise ValueError('Decision times must increase and cannot be in the future')
        last = stamp
        if current != item['digest']:
            scientist = None
        current = item['digest']
        if decision!='approve':
            state, scientist = decision, None
        elif role=='scientist':
            state, scientist = 'scientific_reviewed', person
        elif scientist and state=='scientific_reviewed':
            state = 'approved'
        else:
            raise ValueError('Final approval requires prior independent review of this evidence')
    if current and current!=digest:
        return 'stale'
    return state


def build(root):
    folder = root/'research/review'
    ledger = load(folder/'register.json')
    if not isinstance(ledger,dict) or set(ledger)!=IDS:
        raise ValueError('Expected exactly 52 experiment histories')
    obs = load(root/'dashboard/observations.json')
    if set(obs)!=IDS:
        raise ValueError('Chart inventory mismatch')
    def read(name):
        with (root/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))
    inputs = {key:[] for key in IDS}
    for name in SOURCES:
        for row in read(name):
            inputs[row['week']].append([name,row])
    shared = {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in SHARED}
    extra = {name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in SUPPORT}
    now = datetime.now(timezone.utc)
    output = []
    for row in read('editorial/review.csv'):
        key = row['week']
        if not inputs[key]:
            raise ValueError('Missing experiment measurements')
        binding = [key,row,obs[key],inputs[key],shared,extra]
        digest = hashlib.sha256(json.dumps(binding,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        state = resolve(ledger[key],digest,now)
        output.append(dict(week=int(key),review_digest=digest,review_state=state,
                           publication_approved=state=='approved'))
    if [r['week'] for r in output]!=list(range(1,53)):
        raise ValueError('Expected each experiment exactly once in order')
    return output


if __name__=='__main__':
    for row in build(Path(__file__).resolve().parents[2]):
        print(row['week'],row['review_state'],row['review_digest'])
