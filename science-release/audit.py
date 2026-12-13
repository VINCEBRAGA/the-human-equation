"""Compile the frozen-input results and current, unapproved editorial scope."""
from pathlib import Path
import pandas as pd
import json

P = Path(__file__).resolve().parent
R = P.parent
sources = ['science-execution/results.csv', 'science-validation/validation_results.csv',
           'science-batch3/results.csv','science-batch4/results.csv','science-batch5/results.csv']
base = pd.concat([pd.read_csv(R/f).assign(source=f) for f in sources],ignore_index=True)
assert len(base)==96 and set(base.week)==set(range(1,53))
base.to_csv(R/'science-batch5/consolidated_metrics.csv',index=False)
editor = pd.read_csv(R/'editorial/review.csv')
assert list(editor.week)==list(range(1,53))
def status(w):
    if w in {7,13,23,25,38,41,43}:
        return 'Scoped educational candidate'
    if w in {3,11,19,20,26,27,29,30,35,45,46,52}:
        return 'Revised mechanism awaiting review'
    return 'Robustness or reframing required'
gate = editor[['week','title','method','limitations','next_scientific_action']].rename(
    columns={'title':'story','next_scientific_action':'next_action'})
gate['status'] = gate.week.map(status)
gate['publication_approved'] = False
gate.to_csv(P/'quality_gate.csv',index=False)
(P/'audit.json').write_text(json.dumps(dict(base_rows=len(base),weeks=len(gate),
    status_counts=gate.status.value_counts().to_dict(),publication_approved=0),indent=2))
drafts = ['# The Human Equation — 52 drafts for human review']
for r in editor.itertuples():
    drafts.append(f'## Week {r.week} — {r.title}\n\n{r.draft_finding}\n\nThis is a simulation with fictional data. Method • {r.method}.\n\n{r.limitations.rstrip(".").replace(";", ".")}.\n\n{r.reflection}\n\nExperiment {r.week:03d} · https://github.com/VINCEBRAGA/the-human-equation/tree/v1.1.0-beta/research\n\n#TheHumanEquation #DataScience')
(R/'editorial/posts.md').write_text('\n\n---\n\n'.join(drafts)+'\n')
