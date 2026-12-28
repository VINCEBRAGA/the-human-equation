"""Offline structural checks. Supply the reviewed public HE checkout as argument 1."""
import csv
import hashlib
from html.parser import HTMLParser
import json
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rows(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Closed(HTMLParser):
    def __init__(self):
        super().__init__()
        self.csp = False
        self.links = []
        self.summaries = 0

    def handle_starttag(self, name, attrs):
        require(name in "html meta title style main header b small h1 h2 p div article a section details summary footer".split(),name)
        for k,v in attrs:
            require(k in {'lang','http-equiv','name','charset','content','class','id','href','rel'}, k)
            if k=='href':
                self.links.append(v)
        if name=='summary':
            self.summaries += 1
        if name=='meta' and dict(attrs).get('http-equiv')=='Content-Security-Policy':
            content = dict(attrs)['content']
            self.csp = content=="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"


def main(base):
    library = (base/'beta/profile-research.js').read_bytes()
    require(hashlib.sha256(library).hexdigest()=='3098984534493b7de54e16f19083aede939471f85dea6b4b733cf3c90ab15d84','library revision')
    src = json.JSONDecoder().raw_decode(library.decode().split('const records = ')[1])[0]
    audit = rows(HERE/'reference-audit.csv')
    require(len(src)==len(audit)==len(set(r['id'] for r in audit))==48,'references')
    for i,(r,c) in enumerate(zip(src,audit),1):
        require((r['id'],r['url'],r['finding'],r['limit'])==(c['id'],c['source'],c['original finding'],c['original limit']),i)
        require(c['verification link'].startswith('https://') and c['evidence checked'] and c['editorial action'],i)
        require(any(c[k] for k in ('suggested design','suggested finding','suggested limit'))==(c['decision']!='KEEP'),i)
    require(Counter(c['decision'] for c in audit)=={'KEEP':38,'QUALIFY':8,'CORRECT':2},'tally')
    register = rows(base/'research/experiment_register.csv')
    require(len(register)==52 and all(r['review_state']=='pending' and r['publication_approved']=='False' for r in register),'review status')
    require(next(r for r in register if r['week']=='37')['finding'].startswith('Withdrawn.'),'withdrawal')
    print('PASS 48 references and 52 pending decisions including the withdrawal')
    preview=Closed()
    preview.feed((HERE/'study-preview.html').read_text(encoding='utf-8'))
    require(preview.csp and preview.links==['https://vincebraga.github.io/the-human-equation/#profile','#example'] and preview.summaries==4,'preview')
    print('PASS closed preview structure, restricted links and CSP')
    forecasts=rows(HERE/'benchmark.csv')
    require(len(forecasts)==66,'forecasts')
    for key,n,ties in [('uniform_exact',2187,1200),('highest_weight',20000,0),('proportional',20000,9315)]:
        group=[r for r in forecasts if r['rule']==key]
        require(len(group)==22 and all(int(r['patterns_or_draws'])==n and abs(int(r['count'])/n-float(r['share']))<.00000051 for r in group),key)
        for i in range(1,8):
            item=[r for r in group if r['item']==str(i)]
            require(sorted(r['option'] for r in item)==list('ABC') and sum(int(r['count']) for r in item)==n,i)
        require([int(r['count']) for r in group if r['item']=='lead_tie']==[ties],key)
    print('PASS 63 item-option predictions and 3 tied-lead rates')


if __name__=='__main__':
    main(Path(sys.argv[1]))
