"""Run directly. All approval events live only in a temporary checkout."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import statistics

from check_history import check
from register import build, load, resolve, unique

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
D = load(HERE/'results.json')
NOW = datetime.now(timezone.utc)
HASH = 'a'*64


def event(day, role='scientist', decision='approve', digest=HASH):
    return dict(role=role, decision=decision, digest=digest, reason='Test fixture',
                person='review-fixture' if role=='scientist' else 'VINCEBRAGA',
                utc=f'2001-01-{day:02}T12:00:00Z', evidence='https://example.invalid/test')


def rows(path):
    with path.open(newline='',encoding='utf8') as src:
        return list(csv.DictReader(src))


class Register(unittest.TestCase):
    def test_inventory_and_display(self):
        current = build(ROOT)
        register = rows(ROOT/'research/experiment_register.csv')
        self.assertEqual(len(register),52)
        for result,row in zip(current,register):
            for key,value in result.items():
                self.assertEqual(str(value),row[key])
        obs = load(ROOT/'dashboard/observations.json')
        self.assertEqual({int(k) for k,v in obs.items() if 'review_note' in v},
            {3,8,9,11,16,19,20,21,24,26,28,29,33,35,38,42,46,48,6,17,30,36,40,52})
        for row in register:
            item = obs[row['week']]
            if 'review_note' in item:
                self.assertEqual(item['review_note'],row['finding']+' '+row['limitations'])
        self.assertEqual([round(x,4) for _,x in obs['38']['heldout']],[.2357,.2278,.25])
        self.assertEqual((ROOT/'beta/data/observations.js').read_text(),
                         'const embeddedObservations='+(ROOT/'dashboard/observations.json').read_text()+';\n')

    def test_invalid_records(self):
        with self.assertRaises(ValueError):
            unique([('1',[]),('1',[])])
        for case in [[event(1,'release_approver')],[event(1),event(1,'release_approver')],
                     [event(1),dict(event(2,'release_approver'),person='other-user')],
                     [dict(event(1),person='vincebraga')],[event(1,decision='pass')],
                     [dict(event(1),reason='')],[dict(event(1),evidence='')],
                     [dict(event(1),utc='2999-01-01T00:00:00Z')],
                     [event(1),event(2,'release_approver',digest='b'*64)],
                     [event(1),event(2,decision='hold'),event(3,'release_approver')]]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                resolve(case,HASH,NOW)

    def test_append_only(self):
        prior={'1':[event(1)]}
        check(prior,{'1':[event(1),event(2,'release_approver')]})
        for updated in [{},{'1':[]},{'1':[event(1,decision='hold')]}]:
            with self.assertRaises(ValueError):
                check(prior,updated)

    def test_transitions(self):
        history = []
        for item,state in [(None,'pending'),(event(1),'scientific_reviewed'),
                           (event(2,'release_approver'),'approved'),(event(3,decision='hold'),'hold'),
                           (event(4),'scientific_reviewed'),(event(5,'release_approver'),'approved'),
                           (event(6,'release_approver','revoke'),'revoke')]:
            if item:
                history.append(item)
            self.assertEqual(resolve(history,HASH,NOW),state)

    def test_two_rebuilds_then_changed_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in load(ROOT/'research/manifest.json'):
                f = root/name
                f.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/name,f)
            path=root/'research/review/register.json'
            path.write_text('{}')
            with self.assertRaises(ValueError):
                build(root)
            ledger={str(i):[] for i in range(1,53)}
            path.write_text(json.dumps(ledger))
            self.assertTrue(all(r['review_state']=='pending' for r in build(root)))
            for r in build(root)[:2]:
                ledger[str(r['week'])]=[event(1,digest=r['review_digest']),
                                        event(2,'release_approver',digest=r['review_digest'])]
            path.write_text(json.dumps(ledger))
            before=path.read_bytes()
            for expected in [2,2,1]:
                if expected==1:
                    f=root/'editorial/review.csv'
                    f.write_text(f.read_text().replace(rows(f)[0]['title'],'Changed claim',1))
                subprocess.run([sys.executable,'human-equation-release/build_release.py'],
                               cwd=root,check=True,stdout=subprocess.DEVNULL)
                self.assertEqual(before,path.read_bytes())
                for name in ['research/checks.json','science-release/audit.json']:
                    self.assertEqual(load(root/name)['publication_approved'],expected)
                for name in ['research/experiment_register.csv','science-release/quality_gate.csv',
                             'research/audit.csv','human-equation-release/experiment_register.csv']:
                    data=rows(root/name)
                    self.assertEqual(sum(x['publication_approved']=='True' for x in data),expected)
                    self.assertEqual(data[0]['review_state'],'approved' if expected==2 else 'stale')
                with sqlite3.connect(root/'human-equation-release/research_index.sqlite') as db:
                    self.assertEqual(db.execute('select sum(publication_approved) from experiment').fetchone()[0],expected)
                db.close()


class Analyses(unittest.TestCase):
    def test_goals(self):
        a,_,b,*_=D['6']
        self.assertEqual((a['equal_median'],a['free_median'],b['changed']),(2,3,89))
        self.assertTrue(all(r['mean_improvement']>=0 for r in D['6']))

    def test_network(self):
        r=D['17']
        self.assertEqual((r['exact_id'],r['sampled_id'],r['overlap']),('P0109','P0319',3))
        self.assertAlmostEqual(r['exact_max'],.00653111,7)

    def test_ties(self):
        for row in D['30'].values():
            self.assertEqual(sum(row.values()),1000)
        self.assertEqual(D['30']['maximum']['zero_tie'],60)
        self.assertEqual(D['30']['arithmetic']['positive_tie'],1000)
        self.assertEqual(D['30']['geometric']['unique'],902)

    def check_summary(self,v,r):
        self.assertEqual(len(v),r['n'])
        self.assertAlmostEqual(statistics.mean(v),r['mean'],9)
        self.assertAlmostEqual(statistics.stdev(v)/len(v)**.5,r['mcse'],9)
        self.assertLess(r['low'],r['mean'])
        self.assertLess(r['mean'],r['high'])

    def test_dependence(self):
        table=rows(HERE/'seeds-36.csv')
        self.assertEqual(len({(r['seed'],r['rho']) for r in table}),200)
        for rho in (0,.25,.5,.75,1):
            v=[float(r['diversified'])-float(r['specialist']) for r in table if float(r['rho'])==rho]
            self.check_summary(v,D['36'][str(float(rho))])
        self.assertGreater(D['36']['0.0']['low'],0)
        self.assertLess(D['36']['1.0']['high'],0)
        self.assertGreater(D['36']['common_exact']['specialist'],D['36']['common_exact']['diversified'])

    def test_exploration(self):
        table=rows(HERE/'seeds-40.csv')
        self.assertEqual(len({r['seed'] for r in table}),100)
        for key in ['eps_10','eps_30']:
            v=[100*(float(r[key])-float(r['greedy'])) for r in table]
            self.check_summary(v,D['40'][key])
            self.assertEqual(sum(x>0 for x in v),D['40'][key]['positive'])

    def test_fees(self):
        table=rows(HERE/'seeds-52.csv')
        self.assertEqual([int(r['seed']) for r in table],list(range(2034,2137)))
        self.assertEqual(sum(int(r['wins']) for r in table[:3]),1724)
        for r in table:
            total=sum(int(r[k])*float(r[z]) for k,z in [('wins','avg_win'),('losses','avg_loss')])
            self.assertAlmostEqual(total/1000,float(r['mean']),9)
        self.check_summary([float(r['mean']) for r in table[3:]],D['52']['fresh_gap'])
        self.check_summary([float(r['share']) for r in table[3:]],D['52']['fresh_share'])
        self.assertEqual(sum(float(r['mean'])<0 for r in table[3:]),72)
        self.assertTrue(all(int(r['wins'])>500 for r in table[3:]))


if __name__=='__main__':
    unittest.main()
