"""Stage the conceptual framework in a copy of the unchanged dashboard."""
import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT = Path(__file__).resolve().parents[1]
ANCHOR = '<section id="guided">'
NAV = '<a href="#introduction">About the project</a>'
NEW_NAV = '<a href="#human-value-framework">AI and human value</a>'

def public_notes(staged):
    """Share public explanations with the beta. Keep the archived research data intact."""
    beta = (ROOT / 'beta/index.html').read_text(encoding='utf-8')
    notes = dict(re.findall(r'<template id="scienceNote(37|52)">([^<]+)</template>', beta))
    assert set(notes) == {'37', '52'}
    marker = '<p>${esc(r.finding)}</p>'
    assert staged.count(marker) == 1
    # Only the public display changes. The original finding remains in the index.
    display = '<p>${esc((' + json.dumps(notes) + ')[r.week] ?? r.finding)}</p>'
    return staged.replace(marker, display, 1)


def render(output, use_staged=False):
    source = output / 'index.html' if use_staged else ROOT / 'dashboard/index.html'
    original = source.read_text(encoding='utf-8')
    section = (ROOT / 'dashboard/human-value-framework.html').read_text(encoding='utf-8')
    assert original.count(ANCHOR) == original.count(NAV) == 1
    assert 'id="human-value-framework"' not in original
    staged = original.replace(ANCHOR, section + ANCHOR, 1).replace(NAV, NAV + NEW_NAV, 1)
    assert staged.replace(section, '', 1).replace(NEW_NAV, '', 1) == original
    assert section.count('<tr>') == 8 and section.count('<th scope="col">') == 6
    staged = public_notes(staged)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'index.html').write_text(staged, encoding='utf-8')
    print('Conceptual framework staged; original dashboard data and calculations unchanged.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path)
    parser.add_argument('--staged', action='store_true',
                        help='Extend an existing staged dashboard in the output directory')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            (output / 'index.html').write_bytes((ROOT / 'dashboard/index.html').read_bytes())
            render(output, use_staged=True)
    elif args.output:
        render(args.output, use_staged=args.staged)
    else:
        parser.error('Provide an output directory or --check')
