"""Build evidence.sqlite: every experiment linked to its equations, assumptions, evidence, results, checks and claim.
Usage: python science-evidence/build.py          build and test
       python science-evidence/build.py --check  test only, against a temporary rebuild
Run python publication_verify.py first: it restores science-v5/extensions.sqlite."""
import re, sqlite3, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE)); import checks
csv = lambda f: pd.read_csv(f, keep_default_na=False, dtype=str)
SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE source(source_id TEXT PRIMARY KEY, citation TEXT NOT NULL, year INTEGER NOT NULL, kind TEXT NOT NULL, url TEXT NOT NULL CHECK(url LIKE 'https://%'), read_level TEXT NOT NULL, quality TEXT NOT NULL CHECK(quality IN ('Peer-reviewed','Official or institutional research','Institutional working paper','Preprint','Textbook or reference work','Company page')));
CREATE TABLE parameter(parameter_id TEXT PRIMARY KEY, name TEXT NOT NULL, symbol TEXT, value TEXT NOT NULL, unit TEXT, used_in TEXT NOT NULL, status TEXT NOT NULL, search_done TEXT NOT NULL CHECK(search_done IN ('yes','no')), note TEXT);
CREATE TABLE evidence(evidence_id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES source, parameter_id TEXT NOT NULL REFERENCES parameter, finding TEXT NOT NULL, verdict TEXT NOT NULL CHECK(verdict IN ('supports','supports form only','mixed','contradicts','indirect')), strength TEXT NOT NULL CHECK(strength IN ('High','Moderate','Low')), limits TEXT NOT NULL);
CREATE TABLE equation(equation_id TEXT PRIMARY KEY, name TEXT NOT NULL, formula TEXT NOT NULL, plain_words TEXT NOT NULL, kind TEXT NOT NULL, code TEXT NOT NULL);
CREATE TABLE experiment(week INTEGER PRIMARY KEY CHECK(week BETWEEN 1 AND 52), title TEXT NOT NULL, data TEXT NOT NULL, batch TEXT NOT NULL, reproduced TEXT NOT NULL, knowledge TEXT NOT NULL CHECK(knowledge IN ('math fact','assumed','contradicted assumption')));
CREATE TABLE experiment_equation(week INTEGER REFERENCES experiment, equation_id TEXT REFERENCES equation, PRIMARY KEY(week,equation_id));
CREATE TABLE experiment_parameter(week INTEGER REFERENCES experiment, parameter_id TEXT REFERENCES parameter, PRIMARY KEY(week,parameter_id));
CREATE TABLE result(result_id INTEGER PRIMARY KEY, week INTEGER NOT NULL REFERENCES experiment, metric TEXT NOT NULL, value REAL NOT NULL, unit TEXT, source_file TEXT NOT NULL, current INTEGER NOT NULL);
CREATE TABLE check_result(check_id INTEGER PRIMARY KEY, week INTEGER NOT NULL REFERENCES experiment, kind TEXT NOT NULL CHECK(kind IN ('recalculation','theory','chance','assumption','correction')), description TEXT NOT NULL, expected REAL NOT NULL, published REAL NOT NULL, tolerance REAL NOT NULL, agrees INTEGER NOT NULL CHECK(agrees IN (0,1)), reading TEXT NOT NULL);
CREATE TABLE claim(week INTEGER PRIMARY KEY REFERENCES experiment, current_wording TEXT NOT NULL, supported TEXT NOT NULL, action TEXT NOT NULL, proposed_wording TEXT, reason TEXT NOT NULL, approved TEXT NOT NULL DEFAULT 'no');
CREATE TABLE study(study_id TEXT PRIMARY KEY, citation TEXT NOT NULL, year INTEGER NOT NULL, field TEXT NOT NULL, url TEXT, citation_checked TEXT NOT NULL CHECK(citation_checked IN ('yes','no')), quality TEXT NOT NULL CHECK(quality IN ('Peer-reviewed','Official or institutional research','Institutional working paper','Preprint','Textbook or reference work','Company page')), CHECK(citation_checked='no' OR url LIKE 'https://%'));
CREATE TABLE study_map(equation_id TEXT REFERENCES equation, study_id TEXT REFERENCES study, covers TEXT NOT NULL CHECK(covers IN ('method','evidence')), fit TEXT NOT NULL CHECK(fit IN ('same method','simplified','evidence agrees','evidence conflicts','different question')), note TEXT NOT NULL, PRIMARY KEY(equation_id,study_id));
CREATE TABLE scenario(population TEXT, scenario TEXT, evidence TEXT, ai_enabled REAL, ai_first REAL, ai_native REAL, adaptive REAL, adaptive_ahead REAL, PRIMARY KEY(population,scenario));
CREATE VIEW show_math AS SELECT x.week, x.title, e.formula, e.plain_words, e.kind, x.data, x.knowledge, x.reproduced, c.supported, c.action FROM experiment x JOIN experiment_equation USING(week) JOIN equation e USING(equation_id) JOIN claim c USING(week) WHERE equation_id LIKE 'E%';
CREATE VIEW evidence_for_parameter AS SELECT p.parameter_id, p.name, p.value, p.status, v.verdict, v.strength, v.finding, v.limits, s.citation, s.quality, s.url FROM parameter p LEFT JOIN evidence v USING(parameter_id) LEFT JOIN source s USING(source_id);
CREATE VIEW known_studies AS SELECT m.equation_id, CAST(CASE WHEN m.equation_id LIKE 'E%' THEN substr(m.equation_id,2) END AS INTEGER) AS week, e.name, e.formula, m.covers, m.fit, m.note, s.citation, s.quality, s.citation_checked, s.url FROM study_map m JOIN equation e USING(equation_id) JOIN study s USING(study_id);
CREATE VIEW evidence_gap AS SELECT p.parameter_id, p.name, p.status, p.search_done, COUNT(x.week) AS experiments_affected FROM parameter p LEFT JOIN experiment_parameter x USING(parameter_id) WHERE p.status NOT LIKE 'sourced%' GROUP BY p.parameter_id ORDER BY p.status LIKE 'contradicted%' DESC, experiments_affected DESC;
'''
THEOREM = {4, 8, 15, 16, 27, 30, 31, 37, 38, 39, 41, 42, 48}
def build(path):
    path.unlink(missing_ok=True); db = sqlite3.connect(path); db.executescript(SCHEMA); D = HERE/'data'
    put = lambda t, d, cols=None: db.executemany(f"INSERT INTO {t}{'('+','.join(cols)+')' if cols else ''} VALUES({','.join('?'*d.shape[1])})", d.astype(object).to_numpy().tolist())
    for t in ('source', 'parameter', 'evidence'): put(t, csv(D/f'{t}.csv'))
    m = csv(D/'experiment_math.csv'); rev = csv(ROOT/'editorial/review.csv').set_index('week'); rep = csv(D/'reproduction.csv').set_index('batch').result
    put('equation', csv(D/'equation_core.csv')); put('equation', pd.DataFrame(dict(a=m.equation_id, b=[rev.title[w] for w in m.week], c=m.formula, d=m.plain_words, e=m.kind, f=[b+('/validate.py' if b == 'science-validation' else '/run.py') for b in m.batch])))
    src = csv(D/'source.csv'); put('study', csv(D/'study.csv')); put('study', pd.DataFrame(dict(a=src.source_id, b=src.citation, c=src.year, d='Evidence source', e=src.url, f='yes', g=src.quality))); put('study_map', csv(D/'study_map.csv'))
    ps = {w: s.split() for w, s in zip(m.week, m.parameter_ids)}
    put('experiment', pd.DataFrame([(int(w), rev.title[w], d, b, rep[b], 'contradicted assumption' if {'P01', 'P02'} & set(ps[w]) else 'math fact' if int(w) in THEOREM else 'assumed') for w, d, b in zip(m.week, m.data, m.batch)]))
    put('experiment_equation', pd.DataFrame([(int(w), f'E{int(w):02d}') for w in m.week]+[(52, f'C{i:02d}') for i in range(1, 9)]))
    put('experiment_parameter', pd.DataFrame([(int(w), x) for w, l in ps.items() for x in l]))
    r = csv(ROOT/'human-equation-release/metrics.csv'); put('result', pd.DataFrame(dict(a=range(1, len(r)+1), b=r.week.astype(int), c=r.metric, d=r.value.astype(float), e=r.unit, f=r.source, g=r.current_batch.isin(['1', 'True', 'true']).astype(int))))
    k = checks.run(); k.insert(0, 'check_id', range(1, len(k)+1)); put('check_result', k)
    c = csv(ROOT/'docs/CLAIMS-REVIEW.csv'); c = c[c.location.str.startswith('editorial/posts.md')]; put('claim', pd.DataFrame([(int(re.search(r'\d+$', l).group()), a, s, x, w, y) for l, a, s, x, w, y in zip(c.location, c.exact_claim, c.supported, c.action, c.proposed_wording, c.reason)]), ['week', 'current_wording', 'supported', 'action', 'proposed_wording', 'reason'])
    s = csv(D/'scenario.csv'); put('scenario', s); db.commit(); db.execute('VACUUM'); return db
def test(db):
    q = lambda s: db.execute(s).fetchall(); bad = {}
    def rule(name, sql):
        if (x := q(sql)): bad[name] = x
    if q('SELECT COUNT(*) FROM experiment')[0][0] != 52: bad['52 experiments'] = True
    for t in ('experiment_equation', 'experiment_parameter', 'result', 'claim'): rule(f'every experiment has {t}', f'SELECT week FROM experiment WHERE week NOT IN (SELECT week FROM {t})')
    rule('every experiment reproduced', "SELECT week FROM experiment WHERE reproduced<>'Match'")
    rule('evidence status needs evidence', "SELECT parameter_id FROM parameter WHERE status<>'assumed' AND parameter_id NOT IN (SELECT parameter_id FROM evidence)")
    rule('contradicted needs contradicting evidence', "SELECT parameter_id FROM parameter WHERE status LIKE 'contradicted%' AND parameter_id NOT IN (SELECT parameter_id FROM evidence WHERE verdict='contradicts')")
    rule('every source is used', 'SELECT source_id FROM source WHERE source_id NOT IN (SELECT source_id FROM evidence)')
    rule('math agrees with published numbers', "SELECT week,description,expected,published FROM check_result WHERE kind IN ('recalculation','theory') AND agrees=0")
    weak = ' OR '.join(f"url LIKE '%{w}%'" for w in ('wikipedia', 'gwern', 'news', 'blog', 'medium.com', 'substack', 'reddit', 'linkedin'))
    rule('no encyclopedia, press, blog or personal links', f'SELECT study_id,url FROM study WHERE {weak}')
    rule('every citation confirmed', "SELECT study_id FROM study WHERE citation_checked<>'yes'")
    rule('every study is used', 'SELECT study_id FROM study WHERE study_id NOT IN (SELECT study_id FROM study_map) AND study_id NOT IN (SELECT source_id FROM source)')
    rule('preprints are low strength', "SELECT evidence_id FROM evidence JOIN source USING(source_id) WHERE quality='Preprint' AND strength<>'Low'")
    rule('high strength needs peer review', "SELECT evidence_id FROM evidence JOIN source USING(source_id) WHERE strength='High' AND quality<>'Peer-reviewed'")
    rule('every equation has a study', 'SELECT equation_id FROM equation WHERE equation_id NOT IN (SELECT equation_id FROM study_map)')
    rule('foreign keys', 'PRAGMA foreign_key_check'); rule('no claim marked approved', "SELECT week FROM claim WHERE approved<>'no'")
    if q('PRAGMA integrity_check') != [('ok',)]: bad['integrity'] = True
    assert not bad, bad
    print('PASS: 52 experiments linked to equations, assumptions, results and claims;', q('SELECT COUNT(*) FROM check_result')[0][0], 'checks;', q('SELECT COUNT(*) FROM evidence')[0][0], 'evidence records')
if __name__ == '__main__':
    if '--check' in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            new = build(Path(t)/'x.sqlite'); test(new); old = sqlite3.connect(HERE/'evidence.sqlite'); test(old)
            a, b = list(new.iterdump()), list(old.iterdump()); new.close(); old.close(); assert a == b, 'evidence.sqlite is out of date: run build.py'; print('PASS: evidence.sqlite matches a fresh build')
    else: db = build(HERE/'evidence.sqlite'); test(db); db.close()
