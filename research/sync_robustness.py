from pathlib import Path
import csv,json
root=Path(__file__).resolve().parents[1]
notes={6:'Across overhead assumptions from 0 to 0.25, the median optimal goal count changes from two to one; the share choosing one ranges from 24.6% to 100%. Equal allocation and concave gain are assumed.',12:'Across 20 matched seeds at each of three downstream service means, larger batches increased mean delay. No unaccelerated comparator was tested.',23:'Excluding one of 14 standardized features at a time yields median distances of 0.948–0.969 and rank correlations of 0.965–0.983 with the full profile. Alternative weights and generators remain untested.'}
p=root/'editorial/review.csv'; rows=list(csv.DictReader(p.open())); fields=list(rows[0]);
if 'robustness_update' not in fields: fields.append('robustness_update')
for r in rows:r['robustness_update']=notes.get(int(r['week']),'')
with p.open('w') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
assert len(rows)==52
s='# The Human Equation — 52 educational drafts\n\nAll findings are from fictional data or assumed mathematical models, not empirical evidence.\n'
for r in rows:
 s+=f"\n## Week {r['week']} — {r['title']}\n\n{r['reviewed_claim']}\n\nIn the model: {r['evidence']}.\n\nData science lens: {r['method']}.\n\nModel boundaries: {r['limitations']}\n"
 if r['robustness_update']:s+='\nSensitivity check: '+r['robustness_update']+'\n'
 s+=f"\n{r['reflection']}\n\n#TheHumanEquation #DataScience\n\n---\n"
(root/'editorial/posts.md').write_text(s)
p=root/'dashboard/template.html';s=p.read_text();marker='const robustnessNotes=';
if marker not in s:s=s.replace('const O=__OBS__;','const O=__OBS__;'+marker+json.dumps(notes)+';').replace('${visual(r,m)}','${visual(r,m)}${robustnessNotes[r.week]?`<details><summary>Sensitivity check</summary><p>${esc(robustnessNotes[r.week])}</p></details>`:``}')
p.write_text(s)
