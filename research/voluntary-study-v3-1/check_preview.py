"""Offline structural checks for the fixed demonstration. No live page or visitor data."""
import ast
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'stats'))
import rehearse

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

class Preview(HTMLParser):
    safe = set('html head meta title style body main header span svg circle path g b div h1 h2 p article a section details summary ol li em br footer'.split())
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.csp, self.steps = set(), [], [], 0

    def handle_starttag(self, tag, attrs):
        require(tag in self.safe, tag)
        for key, val in attrs:
            require(key in ('id class http-equiv name content charset lang width height viewbox fill stroke stroke-width stroke-dasharray stroke-linecap stroke-linejoin aria-hidden cx cy r transform d href').split(),key)
            if key == 'href':
                require(val in {'#study','#free','#start'},'external destination')
                self.links.append(val[1:])
            if key == 'id':
                require(val not in self.ids, val)
                self.ids.add(val)
        a = dict(attrs)
        if a.get('http-equiv') == 'Content-Security-Policy':
            self.csp.append(a['content'])
        self.steps += tag == 'summary'

def verify_page(html):
    page = Preview()
    page.feed(html)
    require(page.csp == ["default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"],'unexpected CSP')
    require(page.steps==6 and set(page.links)==page.ids=={'start','study','free'},'disclosures or anchors')
    require('Enrollment closed' in html and 'fictional visitor' in html,'status')
    require(not any(x in html.lower() for x in ['@import','url(', 'https:', 'http:']),'network reference')

def instrument(base):
    data = (base/'beta/profile.js').read_bytes()
    require(sha256(data).hexdigest()=='a8a7dc87afa464e72b9ed7aa379870e7692be19680b2a680c4fb43f414bbd52f','Review quiz revision')
    old = b''.join(line for line in data.splitlines(keepends=True) if b'parent.lifeChart.open()' not in line)
    require(sha256(old).hexdigest()=='1848144fb8ce86124791ca878726a832e44adee92384d572df6f2d808c7edf84','Non-chart changes')
    cards=(base/'beta/profiles-data.js').read_bytes()
    require(sha256(cards).hexdigest()=='3daf272c19fc01170be512a1fcb20e22ef9bec237fe27e38da607da409b6445b','Review profile mapping')
    names=[r['picks'][0].lower() for r in json.JSONDecoder().raw_decode(cards.decode().split('const heProfiles = ')[1])[0][:7]]
    questions=ast.literal_eval(data.decode().split('const questions=')[1].split('\n]')[0]+']')
    current={(i,'ABC'[j]):names[k] for i,q in enumerate(questions,1) for j,(k,_) in enumerate(q[1:])}
    options,_,_=rehearse.forecasts()
    require(current==options and len(options)==21,'Quiz versus benchmark')
    path,prior,side,answer=rehearse.EXAMPLES[1]
    require((path,prior,side,answer)==('CBCCCAA',False,'B','B') and rehearse.REPEATS[1]==path,'Sam fixture')
    score=Counter(options[i,c] for i,c in enumerate(path,1))
    require(score==dict(freedom=3,connection=1,growth=1,meaning=1,money=1),'Sam scoring')

if __name__=='__main__':
    text=(ROOT/'walkthrough.html').read_text(encoding='utf-8')
    verify_page(text)
    for changed in [text+'<form>',text+'<script>',text.replace('#free','//invalid'),text.replace("default-src 'none'","default-src *"),text.replace('Enrollment closed','Join')]:
        try:
            verify_page(changed)
        except ValueError:
            continue
        raise ValueError('unsafe mutation accepted')
    print('PASS closed walkthrough, internal links and five negative tests')
    instrument(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parents[1])
    print('PASS 21 mappings, verified one-line chart change and example scores')
