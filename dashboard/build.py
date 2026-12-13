"""Build one offline dashboard from the index, observations and stress tables."""
import csv
import json
import pathlib
import sqlite3
import sys
from html import escape

p = pathlib.Path(__file__).resolve().parent
root = p.parent
db = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root/'human-equation-release/research_index.sqlite'
with sqlite3.connect(db.resolve().as_uri()+'?mode=ro', uri=True) as c:
    c.row_factory=sqlite3.Row
    data={t:[dict(r) for r in c.execute('select * from '+t)] for t in ['person','experiment','metric','annual','endpoint']}
assert len(data['experiment'])==52 and len(data['metric'])==175

def scenarios(name, size):
    groups={}
    with (root/'research'/name/'results.csv').open() as f:
        for row in csv.DictReader(f):
            groups.setdefault(row['scenario'],{})[row['policy']]=row
    assert len(groups)==size
    table='<div class="scroll"><table><caption>Year ten · Adaptive relative to Human-led</caption><thead><tr><th>Scenario</th><th>Mean gap (points)</th><th>Ahead</th><th>Highest mean</th></tr></thead><tbody>'
    bars='<div class="delta"><span>Fee</span><span>Gap</span><span>Points</span><span>Ahead</span></div>'
    for label,policies in groups.items():
        assert len(policies)==5
        best=max(policies,key=lambda k:float(policies[k]['mean_utility']))
        a=policies['Adaptive']
        gap=float(a['mean_delta_vs_human'])*100
        wins=float(a['share_above_human'])*100
        if name=='combined':
            fee,outage,access=label.split('_')
            if label.endswith('_outage0.04_access1'):
                width=abs(gap)*40
                left=50-width if gap<0 else 50
                color='#99482d' if gap<0 else '#176653'
                bars+=f'<div class="delta"><strong>{fee[3:]}×</strong><div class="track"><i style="left:{left}%;width:{width}%;background:{color}"></i></div><span>{gap:+.3f}</span><span>{wins:.1f}%</span></div>'
            label=f'{fee[3:]}× fees · {float(outage[6:]):.0%} outage · {float(access[6:]):.0%} of baseline access'
        table+=f'<tr><th scope="row">{escape(label.replace("_"," "))}</th><td>{gap:+.4f}</td><td>{wins:.1f}%</td><td>{escape(best)}</td></tr>'
    return table+'</tbody></table></div>',bars

combined,bars=scenarios('combined',12)
stress,_=scenarios('stress',6)
html=(p/'template.html').read_text()
for key,value in [('BARS',bars),('COMBINED',combined),('STRESS',stress),('OBS',(p/'observations.json').read_text()),('DATA',json.dumps(data,allow_nan=False))]:
    assert html.count('__'+key+'__')==1
    html=html.replace('__'+key+'__',value.replace('</','<\\/') if key in ('OBS','DATA') else value)
(p/'index.html').write_text(html)
