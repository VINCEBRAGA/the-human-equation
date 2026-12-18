"""Offline simulation only. No network, subprocess or model adapters."""
from dataclasses import dataclass
from pathlib import Path
import json, time, sqlite3, re

@dataclass(frozen=True)
class Task:
    id: str
    objective: str
    owner: str
    reviewers: tuple[str,...]
    paths: tuple[str,...]
    max_steps: int = 5
    timeout: float = 10
    max_cost_cents: int = 0
    def __post_init__(self):
        if not re.fullmatch(r'HE-PDOS-\d+', self.id) or not self.objective.strip(): raise ValueError('task identity')
        if self.owner in self.reviewers or not self.reviewers or len(set(self.reviewers)) != len(self.reviewers): raise ValueError('independent review required')
        if not 1 <= self.max_steps <= 100 or not 0 < self.timeout <= 60 or self.max_cost_cents != 0: raise ValueError('offline limits')

class Runtime:
    def __init__(self, registry, fixtures, db=':memory:', clock=time.monotonic):
        self.registry=frozenset(registry); self.fixtures=dict(fixtures); self.clock=clock
        self.db=sqlite3.connect(db); self.db.execute('CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, state TEXT)'); self.db.execute('CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY, task TEXT, actor TEXT, action TEXT, result TEXT)'); self.stopped=False
    def log(self,t,a,action,result):
        self.db.execute('INSERT INTO audit(task,actor,action,result) VALUES(?,?,?,?)',(t.id,a,action,result)); self.db.commit()
    def stop(self): self.stopped=True
    def run(self,t):
        if not {t.owner,*t.reviewers} <= self.registry: raise ValueError('unknown agent')
        try:
            self.db.execute('INSERT INTO tasks VALUES(?,?)',(t.id,'running')); self.db.commit()
        except sqlite3.IntegrityError: raise ValueError('duplicate task')
        start=self.clock(); steps=0
        def call(actor,action,path=''):
            nonlocal steps
            steps+=1
            if self.stopped or self.clock()-start >= t.timeout or steps>t.max_steps or actor not in {t.owner,*t.reviewers} or action!='read_fixture' or path not in t.paths or path not in self.fixtures:
                self.log(t,actor,action,'denied'); raise PermissionError('policy denied')
            self.log(t,actor,action,'allowed'); return self.fixtures[path]
        try:
            evidence=[call(t.owner,'read_fixture',p) for p in t.paths]
            # Deterministic role simulation, not independent model reasoning.
            reviews=[{'agent':a,'status':'simulated','evidence_count':len(evidence)} for a in t.reviewers]
            for a in t.reviewers: self.log(t,a,'review','simulated')
            state='awaiting_human_approval'; self.log(t,'A00','approval_gate','pending')
            return {'task':t.id,'state':state,'reviews':reviews,'model_cost_cents':0,'evidence':evidence}
        except Exception:
            state='blocked'; raise
        finally:
            self.db.execute('UPDATE tasks SET state=? WHERE id=?',(state,t.id)); self.db.commit()
    def request_action(self,t,actor,action):
        # No mutation capability exists, including for purported founder identities.
        self.log(t,actor,action,'denied'); raise PermissionError('offline gateway denies external actions')
    def audit(self): return self.db.execute('SELECT task,actor,action,result FROM audit ORDER BY seq').fetchall()

def registry(root):
    ids=[]
    for p in sorted((root/'.agents').glob('*.md')):
        m=re.match(r'# (A\d\d)\b',p.read_text())
        if not m: raise ValueError(p.name)
        ids.append(m.group(1))
    if len(ids)!=14 or set(ids)!={f'A{i:02}' for i in range(14)}: raise ValueError('registry incomplete')
    return ids

def demo():
    r=Runtime(registry(Path(__file__).resolve().parents[1]),{'fixture/acceptance':'Synthetic acceptance checklist; no live data.'})
    t=Task('HE-PDOS-010','Review synthetic acceptance','A09',('A10','A00'),('fixture/acceptance',))
    print(json.dumps({'result':r.run(t),'audit':r.audit()},indent=2))
if __name__=='__main__': demo()
