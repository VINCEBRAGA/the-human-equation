import numpy as np,pandas as pd,json
from pathlib import Path
P=Path(__file__).parent
r=np.random.default_rng(42); d=pd.read_csv(P/'original.csv'); n=len(d)
q=lambda k:d[k].to_numpy()/100
clip=lambda x:np.clip(x,0,1)
a=q('digital_skill'); l=q('learning_skill'); ready=(a+l)/2
age=d.age.to_numpy(); d['life_stage']=pd.cut(age,[17,29,44,59,80],labels=['18–29','30–44','45–59','60–80'])
# Seven distinct outcomes, all on 0–1 scale. Preference weights are simulated, not inferred assessments.
x=np.array([(.6*q('purpose_clarity')+.4*q('enjoyment')),clip(np.log1p(d.annual_income_units.to_numpy()/10000)/3),(.7*q('health_self_rating')+.3*(1-d.stress.to_numpy()/10)),q('social_support'),(.5*l+.5*q('domain_skill')),q('autonomy'),q('contribution_opportunity')]).T
names=['Meaning','Money','Wellbeing','Connection','Growth','Freedom','Contribution']
w=r.dirichlet(np.ones(7)*2,n)
for j,k in enumerate(names):d['outcome_'+k.lower()]=x[:,j];d['priority_'+k.lower()]=w[:,j]
d['ai_readiness']=ready;d['privacy_preference']=r.uniform(0,1,n);d['weekly_effort_budget']=r.uniform(2,8,n);d['personal_value']=(x*w).sum(1)
d.to_csv(P/'people.csv',index=False)
# Each experiment has a distinct explicit response function; common scenario assumptions are educational.
# output is a 0–100 score, higher is better; interventions bounded by remaining headroom.
rows=[]
def add(title,method,lesson,base,driver,fn,formula):
    b=clip(np.asarray(base)+np.zeros(n)); j=driver; vals=[]; net=[]
    for c,(gain,cost) in enumerate([(0,0),(.12,.005),(.25,.015),(.40,.035)]):
        t=gain*(.3+.7*ready); z=clip(fn(t,c)); vals.append(z); net.append((z-b)*w[:,j]-cost*(1+d.privacy_preference.to_numpy()))
    vals[0]=b;net[0]=np.zeros(n); V=np.array(vals).T; N=np.array(net).T
    assert V.shape==(n,4) and np.isfinite(V).all()
    best=N.argmax(1); means=V.mean(0)*100; shares=np.bincount(best,minlength=4)/n*100
    rows.append(dict(week=len(rows)+1,title=title,method=method,lesson=lesson,driver=names[j],formula=formula,means=means.round(2).tolist(),shares=shares.round(1).tolist(),values=(V*100).round(2).tolist(),net=(N*100).round(3).tolist(),insight=f'{means[0]:.1f} → {means[3]:.1f} points under the native scenario; {shares[0]:.1f}% retain the human-led baseline after modeled costs.'))
# compact model definitions
p=q('purpose_clarity'); s=q('social_support'); h=q('health_self_rating'); u=q('autonomy'); e=q('enjoyment'); k=q('domain_skill'); ad=q('adaptability'); conf=q('decision_confidence'); v=q('benevolence_value'); sleep=d.sleep_hours.to_numpy(); work=d.work_study_hours.to_numpy(); learn=d.learning_hours.to_numpy(); social=d.social_hours.to_numpy(); priv=d.privacy_preference.to_numpy(); bval=(x*w).sum(1)
# helper for explicit saturating interventions
F=lambda b,t:b+(1-b)*t
add('What makes life valuable?','Weighted utility','Your priorities change the meaning of improvement.',bval,0,lambda t,c:(F(x,t[:,None])*w).sum(1),'sum(weight × outcome)')
add('Your possible futures','Goal probability','Readiness and support shape possible futures.',.15+.25*p+.2*ad+.15*s,0,lambda t,c:.15+.25*p+.2*ad+.15*s+t-(c*.025)*(1-ready),'0.15 + .25 purpose + .2 adaptability + .15 support + gain − dependency')
add('What drives a satisfying life?','Structural response','Relationships and health can matter more than technology itself.',(.3+.25*p+.25*s+.2*h),2,lambda t,c:.3+.25*p+.25*F(s,t)+.2*F(h,t),'0.3 + .25 purpose + .25 support + .2 health')
add('What matters most?','Finite difference sensitivity','A small change in a sensitive driver can matter greatly.',w.max(1),0,lambda t,c:w.max(1)*(1+t),'maximum marginal utility weight × (1 + gain)')
add('Why your priorities differ','Local sensitivity','The same improvement has different personal value.',(w*(1-x)).max(1),0,lambda t,c:(w*(1-x)).max(1)*(1+t),'max(weight × remaining headroom) × (1 + gain)')
add('Where can you improve?','Gap closure','Room to improve is not the same as importance.',x.min(1),2,lambda t,c:F(x.min(1),t),'minimum outcome + remaining gap × gain')
add('Can you have everything?','Balanced utility','A weak dimension can limit an otherwise strong life.',np.prod(x+.001,axis=1)**(1/7),0,lambda t,c:np.prod(F(x,t[:,None])+.001,axis=1)**(1/7),'geometric mean of seven outcomes')
add('What should you invest in first?','Greedy allocation','Spend effort where weighted improvement is largest.',bval,0,lambda t,c:bval+t*(w*(1-x)).max(1),'baseline utility + gain × largest weighted gap')
add('Everyone gets 24 hours','Time composition','Time released must go somewhere.',(learn+social)/24,5,lambda t,c:(learn+social+work*t)/24,'(learning + social + work × gain)/24')
add('The AI time dividend','Time counterfactual','People with different routines gain different amounts.',1-work/24,5,lambda t,c:1-work*(1-t)/24,'1 − remaining work hours/24')
add('Small habits, different futures','Compound growth','Small repeated changes accumulate.',l,4,lambda t,c:1-(1-l)*np.exp(-12*t/4),'1 − (1 − learning skill) exp(−3 gain)')
add('Why faster is not always better','Queue response','Congestion falls nonlinearly when capacity rises.',1-(.5+.4*work/24),5,lambda t,c:1-(.5+.4*work/24)/(1+t),'1 − utilization/(1 + gain)')
add('What should you automate?','Task allocation','Not every activity is equally suitable for automation.',1-work/24,5,lambda t,c:1-work*(1-t*a)/24,'1 − work × (1 − gain × digital skill)/24')
add('When convenience becomes dependency','Outage stress test','Convenience can create fragility.',u,5,lambda t,c:clip(u+t*(1-u)-c*.06*(1-ready)),'autonomy + gain − outage penalty')
add('Designing your ideal day','Budget allocation','Reallocate time toward your preferred activity.',bval,5,lambda t,c:bval+work*t/24*np.maximum(w[:,3],w[:,4]),'utility + released time × preferred activity weight')
add('The lottery of birth','Opportunity gap','Access may narrow inherited gaps.',q('childhood_resources'),4,lambda t,c:F(q('childhood_resources'),t),'resources + remaining gap × gain')
add('Your invisible network','Reach proxy','Connections can open doors.',s,3,lambda t,c:1-(1-s)*np.exp(-2*t),'1 − (1 − support) exp(−2 gain)')
add('Who you know changes your future','Diffusion probability','Multiple contacts increase the chance of opportunity.',1-(1-s)**2,3,lambda t,c:1-(1-F(s,t))**2,'1 − (1 − contact probability)^2')
add('More connected, less close','Quadratic response','More interaction can eventually crowd out closeness.',s,3,lambda t,c:s+t*(1-s)-2*t*t,'support + gain × gap − 2 gain²')
add('Finding where you belong','Distance score','Similarity is only one part of belonging.',1-abs(v-s),3,lambda t,c:1-abs(v-(s+t*(v-s))),'1 − absolute preference mismatch')
add('Your nonhuman colleague','Complementarity','Joint capability can exceed either contribution alone.',k,4,lambda t,c:k+t*(1-k)*l,'skill + gain × gap × learning ability')
add('A supportive environment','Reliability model','Multiple sources of support can reduce isolation.',s,3,lambda t,c:1-(1-s)*(1-t),'1 − probability all support sources fail')
add('Who are you becoming?','Profile distance','Personal growth need not mean becoming someone else.',1-abs(q('openness')-ad),4,lambda t,c:1-abs(q('openness')-F(ad,t)),'1 − absolute openness/adaptability difference')
add('Confidence versus competence','Absolute error','Confidence is useful when it matches ability.',1-abs(conf-k),4,lambda t,c:1-abs(F(conf,t)-F(k,t*l)),'1 − absolute confidence/skill gap')
add('Why AI affects people differently','Interaction response','Readiness changes the response to assistance.',k,4,lambda t,c:F(k,t*ready),'skill + gap × gain × readiness')
add('The economics of wellbeing','Stress response','Time savings and dependency can pull in opposite directions.',1-d.stress.to_numpy()/10,2,lambda t,c:1-d.stress.to_numpy()/10+t*work/24-c*.025*(1-ready),'1 − stress + time benefit − dependency')
add('Could AI help you start again?','Transition probability','Adaptability changes the chance of a successful transition.',ad,4,lambda t,c:1-(1-ad)*(1-t*l),'1 − probability both transition routes fail')
add('Your life at different ages','Age interaction','The same assistance can have different modeled relevance by age.',u,5,lambda t,c:F(u,t*(.5+age/160)),'autonomy + gap × gain × age factor')
add('Becoming more independent','Autonomy trade-off','Assistance can increase independence or reduce it.',u,5,lambda t,c:u+t*(1-u)-c*.035*(1-ready),'autonomy + assistance − dependency')
add('What should you learn next?','Skill gap ranking','Learning the weakest skill may open new options.',np.minimum(k,l),4,lambda t,c:F(np.minimum(k,l),t),'minimum skill + gap × gain')
add('Can AI accelerate learning?','Exponential learning curve','Learning speed and final mastery are different.',l,4,lambda t,c:1-(1-l)*np.exp(-t*learn),'1 − remaining skill gap × exp(−gain × practice)')
add('Smarter with AI, weaker without it?','Skill stock and decay','Assisted performance can hide independent skill loss.',k,4,lambda t,c:k+t*l*(1-k)-c*.05*(1-l),'skill + practice gain − delegation decay')
add('What makes your skills valuable?','Scarcity proxy','A skill can lose scarcity as technology spreads.',k,1,lambda t,c:k*(1-t)+t*q('social_skill'),'domain scarcity declines while social skill gains weight')
add('Your comparative advantage','Relative productivity','Your best contribution depends on alternatives.',k/(k+l+.001),4,lambda t,c:F(k,t)/(F(k,t)+F(l,t*.5)+.001),'domain productivity / total productivity')
add('Your next career','Cosine similarity','Transferable skill combinations matter.',(k+l)/np.sqrt(2*(k*k+l*l)+.001),4,lambda t,c:(F(k,t)+F(l,t))/np.sqrt(2*(F(k,t)**2+F(l,t)**2)+.001),'cosine similarity to balanced target skills')
add('Your future skill portfolio','Diversification','Balanced capabilities can protect against change.',np.sqrt(k*l),4,lambda t,c:np.sqrt(F(k,t)*F(l,t*.5)),'geometric mean of two skills')
add('Which decisions remain human?','Expected loss','The cost of errors matters more than speed.',conf,5,lambda t,c:conf+t*(1-conf)-c*.03*(1-ready),'1 − modeled error probability − delegation penalty')
add('When should you trust AI?','Calibration proxy','Confidence should track accuracy.',1-(conf-k)**2,5,lambda t,c:1-(conf-F(k,t))**2,'1 − squared confidence error')
add('Changing your mind','Bayesian update','Evidence should change beliefs in proportion to its strength.',conf,5,lambda t,c:conf*(1+t)/(1+conf*t),'posterior with likelihood ratio 1 + gain')
add('Learning from mistakes','Feedback update','Useful feedback can improve judgment.',ad,4,lambda t,c:ad+t*(1-ad)*l,'current ability + learning rate × error')
add('When should you stop trying?','Stopping threshold','Continuing is not always worth the effort.',1-abs(p-.5),5,lambda t,c:1-abs(p-(.5+t*.2)),'proximity to modeled stopping threshold')
add('The value of having options','Option probability','Alternatives can protect against uncertainty.',u,5,lambda t,c:1-(1-u)*(1-t)**2,'1 − probability all three options fail')
add('Your personal decision system','Decision rule','A simple rule can outperform indiscriminate delegation.',conf,5,lambda t,c:np.where(ready>.5,F(conf,t),conf-t*.1),'assist only above readiness threshold')
add('What matters when everything is possible?','Preference concentration','More options do not remove the need for priorities.',(w*x).sum(1),0,lambda t,c:(w*F(x,t[:,None]*w)).sum(1),'weighted outcomes with preference-directed gain')
add('Privacy versus convenience','Utility trade-off','Privacy preferences change the value of convenience.',u,5,lambda t,c:u+t*(1-u)-t*priv,'autonomy + convenience − privacy loss')
add('When success contradicts values','Alignment distance','Achievement is not always alignment.',1-abs(q('achievement_value')-e),0,lambda t,c:1-abs(q('achievement_value')-F(e,t)),'1 − achievement/enjoyment mismatch')
add('Optimizing the wrong things','Proxy divergence','Improving a target can damage another outcome.',(k+h)/2,2,lambda t,c:(F(k,t)+clip(h-t*.5))/2,'mean of productivity and health after trade-off')
add('Can giving create value?','Social utility','Contribution can be a valued outcome itself.',x[:,6],6,lambda t,c:F(x[:,6],t*v),'contribution + gap × gain × benevolence')
add('Would AI make the same choices?','Preference mismatch','Delegation can introduce a different objective.',1-abs(v-p),0,lambda t,c:1-abs(v-(p+t*(.5-p))),'1 − distance from personal preference')
add('What should never be delegated?','Constraint rule','Personal boundaries can override efficiency.',u,5,lambda t,c:np.where(priv>.7,u,F(u,t)),'no change when privacy constraint binds')
add('Designing your AI portfolio','Separable optimization','Choose different approaches for different outcomes.',bval,0,lambda t,c:(w*np.maximum(x,F(x,t[:,None])-c*.02*priv[:,None])).sum(1),'weighted best of baseline and assisted outcome')
add('Your future self','Integrated scenario','The future is a combination of gains and trade-offs.',bval,0,lambda t,c:(w*clip(F(x,t[:,None])-c*.025*(1-ready[:,None]))).sum(1),'weighted seven-outcome scenario with dependency penalty')
assert len(rows)==52
(P/'results.json').write_text(json.dumps(rows,separators=(',',':')))
pd.DataFrame([{k:v for k,v in z.items() if k not in ('values','net')} for z in rows]).to_csv(P/'weekly_results.csv',index=False)
print([(z['week'],z['means'][0],z['means'][3]) for z in rows])
