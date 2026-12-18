import numpy as np,pandas as pd
r=np.random.default_rng(42); n=1000
s=lambda: r.integers(0,101,n)
d=pd.DataFrame({'person_id':[f'P{i:04}' for i in range(1,n+1)],'age':r.integers(18,81,n),'childhood_resources':s(),'education_years':r.integers(6,23,n),'purpose_clarity':s(),'enjoyment':s(),'contribution_opportunity':s(),'livelihood_fit':s(),'openness':s(),'conscientiousness':s(),'extraversion':s(),'agreeableness':s(),'emotional_stability':s(),'social_support':s(),'autonomy':s(),'learning_skill':s(),'digital_skill':s(),'social_skill':s(),'domain_skill':s(),'decision_confidence':s(),'risk_tolerance':s(),'adaptability':s(),'achievement_value':s(),'security_value':s(),'benevolence_value':s(),'self_direction_value':s(),'universalism_value':s(),'health_self_rating':s()})
t=r.dirichlet([8,5,2,2,2,3,2],n)*24;t=np.round(t,2);t[:,-1]=np.round(24-t[:,:-1].sum(1),2)
for i,k in enumerate(['sleep_hours','work_study_hours','care_hours','learning_hours','social_hours','leisure_hours','other_hours']):d[k]=t[:,i]
d['annual_income_units']=np.round(np.exp(9.7+.025*d.education_years+.005*d.domain_skill+r.normal(0,.65,n)),0).astype(int)
d['savings_months']=np.round(r.gamma(2,2,n),1)
d['life_satisfaction']=np.clip(np.round(3+.025*d.purpose_clarity+.025*d.social_support+.02*d.health_self_rating+r.normal(0,1.6,n),1),0,10)
d['stress']=np.clip(np.round(6-.025*d.autonomy-.02*d.social_support+r.normal(0,1.5,n),1),0,10)
d['community_hours_month']=r.poisson(2+d.benevolence_value/20)
d['ai_use_hours_week']=np.round(r.uniform(0,10,n),1)
d.to_csv('/mnt/data/1000_imagined_lives.csv',index=False)
print(d.shape,d.life_satisfaction.mean(),d[['purpose_clarity','social_support','health_self_rating','life_satisfaction']].corr().iloc[-1].round(3));print(d.groupby(d.social_support>=50).life_satisfaction.mean())
