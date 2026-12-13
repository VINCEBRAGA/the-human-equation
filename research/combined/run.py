from pathlib import Path
import pandas as pd, numpy as np
import sys
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[2]; out=Path(__file__).parent
src=(root/'science-integrated/run.py').read_text(); src=src[:src.index("cols=['seed'")]; src=src.replace('P=Path(__file__).parent; root=P.parent',f'P=Path({str(out)!r}); root=Path({str(root)!r})').replace('for eff in [.7,1,1.3]:','for eff in [1.0]:')
scenarios={}
for fee in [1,2,4,8]:
 for outage,access in [(.04,1),(.25,.5),(.50,.25)]:
  scenarios[f'fee{fee}_outage{outage}_access{access}']={'<.04':f'<{outage}','fees=T.fee.values.reshape(n,4,4)':f'fees={fee}*T.fee.values.reshape(n,4,4)','access=p.access.values':f'access={access}*p.access.values'}
rows=[]; checks_all=[]
for name, replacements in scenarios.items():
 code=src
 for a,b in replacements.items():
  assert a in code; code=code.replace(a,b)
 ns={'__file__':__file__}; exec(compile(code,'integrated_scenario','exec'),ns)
 e=pd.DataFrame(ns['ends'],columns=['seed','efficiency','policy','person_id','utility']); w=e.pivot(index=['seed','person_id'],columns='policy',values='utility'); human=w['Human-led'];
 for policy in w:
  d=w[policy]-human; rows.append([name,policy,w[policy].mean(),d.mean(),(d>0).mean(),(w[policy]>=w.max(axis=1)-1e-12).mean()])
 for c in ns['checks']: checks_all.append([name,*c])
 print(name,flush=True)
pd.DataFrame(rows,columns=['scenario','policy','mean_utility','mean_delta_vs_human','share_above_human','share_joint_best']).to_csv(out/'results.csv',index=False)
pd.DataFrame(checks_all,columns=['scenario','seed','efficiency','policy','time_error','cash_error','privacy_violations']).to_csv(out/'checks.csv',index=False)
