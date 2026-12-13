import sqlite3,json,pathlib,sys
p=pathlib.Path(__file__).parent
c=sqlite3.connect(sys.argv[1] if len(sys.argv)>1 else p.parent/'human-equation-release/research_index.sqlite'); c.row_factory=sqlite3.Row
D={t:[dict(r) for r in c.execute('select * from '+t)] for t in ['person','experiment','metric','annual','endpoint']}
(p/'index.html').write_text((p/'template.html').read_text().replace('__OBS__',(p/'observations.json').read_text()).replace('__DATA__',json.dumps(D,allow_nan=False).replace('</','<\\/')))
