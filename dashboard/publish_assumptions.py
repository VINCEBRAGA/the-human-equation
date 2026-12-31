"""Render the public assumptions register without changing simulation outputs."""
import argparse
import csv
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["Parameter","Value(s)","Where used (file/function)","Rationale","Source","Sensitivity tested (range)","Status"]
LINK = '<p><a href="assumptions.html">Assumptions register: values, rationale and sensitivity coverage</a></p>'
ANCHOR = '<button id="download">Export all research metrics (CSV)</button>'

def render(output):
    source = ROOT / 'research/assumptions.csv'
    with source.open(encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        assert next(reader) == FIELDS
        rows = list(reader)
    assert rows and all(len(r) == len(FIELDS) and all(r) for r in rows)
    assert len({r[0] for r in rows}) == len(rows)
    assert {r[0] for r in rows if r[0].startswith('Experiment ')} == {f'Experiment {n:02}' for n in range(1, 53)}
    table_md = '| ' + ' | '.join(FIELDS) + ' |\n| ' + ' | '.join(['---'] * len(FIELDS)) + ' |\n'
    table_md += ''.join('| ' + ' | '.join(r) + ' |\n' for r in rows)
    doc = (ROOT / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
    assert doc.endswith(table_md), 'Markdown and canonical CSV differ'
    intro = doc[:-len(table_md)].strip().split('\n\n')
    intro_html = ''.join('<p>' + escape(p) + '</p>' for p in intro[1:])
    head = ''.join('<th scope="col">' + escape(x) + '</th>' for x in FIELDS)
    body = ''.join('<tr><th scope="row">' + escape(r[0]) + '</th>' + ''.join('<td>' + escape(x) + '</td>' for x in r[1:]) + '</tr>' for r in rows)
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Assumptions register | Lifny · My Life with AI</title>'
            '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 44 44\'%3E%3Ccircle cx=\'22\' cy=\'22\' r=\'22\' fill=\'%23183C34\'/%3E%3Cg fill=\'none\' stroke=\'%23C1A16D\' stroke-width=\'2.4\'%3E%3Ccircle cx=\'22\' cy=\'13\' r=\'4\' fill=\'%23C1A16D\'/%3E%3Cpath d=\'M4 21Q20 19 28 41M42 20Q30 19 22 29\'/%3E%3C/g%3E%3C/svg%3E">'
            '<style>body{font:16px/1.55 system-ui,sans-serif;color:#183C34;background:#F5F1E8;max-width:1500px;margin:auto;padding:1.25rem}a{color:#183C34}nav{display:flex;flex-wrap:wrap;gap:1rem}nav a{padding:.5rem 0}h1{line-height:1.15;font:400 clamp(34px,5vw,56px)/1.1 Georgia,serif;letter-spacing:-.03em}p{max-width:95ch}.scroll{overflow:auto;max-width:100%;max-height:70vh;border:1px solid #8DAB98}table{border-collapse:collapse;min-width:1250px;width:100%;background:white}th,td{text-align:left;vertical-align:top;padding:.75rem;border-bottom:1px solid #D5DDD2;overflow-wrap:anywhere}thead th{position:sticky;top:0;background:#183C34;color:white;z-index:1}tbody th{min-width:10rem}td{min-width:9rem}caption{text-align:left;padding:1rem;font-weight:bold}tr:nth-child(even){background:#F5F1E8}a:focus-visible,.scroll:focus-visible{outline:3px solid #7A5F33;outline-offset:3px}</style></head><body>'
            '<nav aria-label="Navigation"><a href="../">Lifny · My Life with AI</a> · <a href="index.html#about">Back to dashboard</a> · <a href="assumptions.csv" download>Download register CSV</a></nav>'
            '<main><h1>Assumptions register</h1>' + intro_html +
            '<p>Scroll within the table to read all seven columns. Keyboard users can focus the table region and use the arrow keys.</p>'
            '<div class="scroll" tabindex="0" role="region" aria-label="Assumptions table"><table><caption>' + str(len(rows)) +
            ' parameter groups and experiment specifications</caption><thead><tr>' + head + '</tr></thead><tbody>' + body +
            '</tbody></table></div></main><footer><p>Being better at being human.</p></footer></body></html>')
    index = (ROOT / 'dashboard/index.html').read_text(encoding='utf-8')
    assert index.count(ANCHOR) == 1 and LINK not in index
    published = index.replace(ANCHOR, LINK + ANCHOR, 1)
    assert published.replace(LINK, '', 1) == index
    output.mkdir(parents=True, exist_ok=True)
    (output / 'index.html').write_text(published, encoding='utf-8')
    (output / 'assumptions.html').write_text(page, encoding='utf-8')
    (output / 'assumptions.csv').write_bytes(source.read_bytes())
    assert page.count('<tr>') == len(rows) + 1
    print(f'Assumptions register: {len(rows)} rows; Markdown/CSV match; staged dashboard link only.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        with TemporaryDirectory() as tmp:
            render(Path(tmp))
    elif args.output:
        render(args.output)
    else:
        parser.error('Provide an output directory or --check')
