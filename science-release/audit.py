"""Compile the frozen-input results and current editorial scope and review decisions."""
from pathlib import Path
import pandas as pd
import json, runpy

P = Path(__file__).resolve().parent
R = P.parent
sources = ['science-execution/results.csv', 'science-validation/validation_results.csv',
           'science-batch3/results.csv','science-batch4/results.csv','science-batch5/results.csv']
base = pd.concat([pd.read_csv(R/f).assign(source=f) for f in sources],ignore_index=True)
assert len(base)==96 and set(base.week)==set(range(1,53))
base.to_csv(R/'science-batch5/consolidated_metrics.csv',index=False)
editor = pd.read_csv(R/'editorial/review.csv')
assert list(editor.week)==list(range(1,53))
review = runpy.run_path(str(R/'research/review/register.py'))
def status(w):
    if w in {6,17,30,36,40,52}:
        return 'Supplementary analysis'
    if w in {3,8,9,11,16,19,20,21,24,26,28,29,33,35,38,42,46,48}:
        return 'Clarified scope'
    return 'Educational simulation'
gate = editor[['week','title','method','limitations','next_scientific_action']].rename(
    columns={'title':'story','next_scientific_action':'next_action'})
gate['status'] = gate.week.map(status)
gate['finding'] = editor.draft_finding
gate = gate.merge(pd.DataFrame(review['build'](R)),on='week',validate='one_to_one')
gate.to_csv(P/'quality_gate.csv',index=False)
(P/'audit.json').write_text(json.dumps(dict(base_rows=len(base),weeks=len(gate),
    status_counts=gate.status.value_counts().to_dict(),review_counts=gate.review_state.value_counts().to_dict(),
    publication_approved=int(gate.publication_approved.sum())),indent=2))
drafts = ['# The Human Equation — 52 drafts for human review']
for r in editor.itertuples():
    drafts.append(f'## Week {r.week} — {r.title}\n\n{r.draft_finding}\n\nThis is a simulation with fictional data. Method • {r.method}.\n\n{r.limitations.rstrip(".").replace(";", ".")}.\n\n{r.reflection}\n\nExperiment {r.week:03d} · https://github.com/VINCEBRAGA/the-human-equation/tree/main/research\n\n#TheHumanEquation #DataScience')
(R/'editorial/posts.md').write_text('\n\n---\n\n'.join(drafts)+'\n')
