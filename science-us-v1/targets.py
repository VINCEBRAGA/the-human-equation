"""Published US figures used by generate.py. Every number here is traced in evidence_register.csv."""
import numpy as np
# Census Vintage 2025 resident population (S1): region x [18-24, 25-44, 45-64, 65+]
REGION={'Northeast':[5316194,15577995,14175891,11662579],'Midwest':[6598551,18079215,16518175,13626957],
        'South':[12513997,35579611,31968176,24763730],'West':[7508117,22648241,18662258,0]}
WEST65=None # West 65+ was cut off in the retrieved text; generate.py infers it from the BLS 65+ total (S2)
BLS65=61668e3; BLS5564=41137e3; BLS75=25656e3; EP75=.079
BANDS=['18-24','25-34','35-44','45-54','55-64','65-74','75+']; EDGES=[18,25,35,45,55,65,75,91]
EDU=['Less than HS','HS graduate','Some college/associate','Bachelor','Advanced']
# BLS CPS table 7b 2025 (S2): population (000) by education
EDU_POP={'16-24':[12685,11796,10907,3960,419],'25-54':[9250,33830,31227,35423,21352],'55-64':[3689,11843,10684,9349,5571],'65+':[6069,18518,15936,12134,9010]}
EP={'16-24':[.256,.608,.570,.748,.697],'25-54':[.643,.742,.806,.856,.892],'55-64':[.490,.594,.645,.713,.754],'65+':[.115,.152,.186,.218,.251]}
# Census PINC-01 2025 personal income percentiles 25/50/75/90/95/99 (S3, read through a secondary site)
INC={(18,24):[5636,17420,36336,58428,76060,128287],(25,29):[27622,49870,76060,110772,137272,225878],(30,34):[33795,56980,91671,140530,189192,377349],
(35,39):[35025,61990,105946,161748,222765,468393],(40,44):[35635,64500,110782,175722,249109,560155],(45,49):[35721,65320,110886,177352,253003,577262],
(50,54):[34733,62110,110379,177540,254353,586121],(55,59):[30310,59250,107172,171228,244069,555830],(60,64):[22999,51060,92389,149619,210042,461712],
(65,69):[19262,37700,77258,132798,187701,419172],(70,74):[19457,36180,70167,121807,168964,361234],(75,90):[18250,31640,60674,105803,146568,312385]}
# BLS median weekly earnings 2025 relative to HS (S4,S5): 770, 966, 1062, [Bachelor not retrieved -> geometric interpolation], ~1876 (master's)
EARN=np.array([770,966,1062,np.sqrt(1062*1876)*1.08,1876])/966.; SEXRATIO=1089/1326
# ATUS 2025 Table 3 (S6) hours/day: personal care, eating, household, purchasing, careHH, careNonHH, work, education, org/civic/relig, leisure, phone, other
A={'15-19':[10.93,1.18,.71,.38,.07,.06,.71,3.45,.51,5.66,.18,.16],'20-24':[10.44,1.13,1.37,.62,.41,.07,3.85,.88,.19,4.67,.17,.21],
'25-34':[9.82,1.13,1.58,.59,.79,.04,4.58,.42,.13,4.50,.11,.29],'35-44':[9.40,1.16,1.98,.72,1.23,.09,4.83,.09,.17,3.89,.12,.32],
'45-54':[9.49,1.22,2.18,.66,.51,.27,4.70,.03,.25,4.30,.17,.23],'55-64':[9.67,1.19,2.18,.75,.16,.24,3.83,.04,.28,5.21,.19,.26],
'65-74':[9.63,1.27,2.74,.88,.13,.25,1.14,.03,.46,6.90,.31,.28],'75+':[9.87,1.49,2.73,.82,.09,.14,.26,0,.42,7.39,.41,.37]}
A['18-24']=list(np.array(A['15-19'])*2/7+np.array(A['20-24'])*5/7)
MENWORK={'18-24':.61*2/7+4.70*5/7,'25-34':4.96,'35-44':5.90,'45-54':5.29,'55-64':4.12,'65-74':1.24,'75+':.39}
SLEEP=9.03; SOCIALIZING=35/60; READING=16/60
CHILDCARE={'u6':2.3,'6-17':47/60}; CHILDCARE_SEX={'F':2.8/2.3,'M':1.7/2.3}
# SHED 2025 (S7,S8)
SAV_INC=[.21,.39,.55,.75]; SAV_AGE=[.37,.49,.55,.71]; SAV_U100=.18; SAV_U500=.30
VARY=[.46,.36,.28,.21]; LAYOFF=.07; LEFTOVER=[.22,.19,.28,.18,.12]
# NHIS (S9 2021, S10 2025, S11 2020)
FP_AGE=[.069,.168,.226]; FP_POOR=[.162,.428,.430]
LONELY=.054; LONELY_AGE=[.069,.055,.049,.047]; LONELY_FP=.125; LONELY_OK=.042; SUPPORTED=.775
AI_AGE=[.66,.61,.42,.23] # Pew Feb 2026 (S12): 18-29,30-49,50-64,65+
# v1.1: education and employment gradients in health (S18 2018, S19 2017, age-adjusted; rescaled to current totals)
FP_EDU=[.252,.167,.131,.061,.061]; FP_EMP=.064
LONELY_PART=[.17,.06] # Pew 2018 (S20): divorced/never married, married; only the ratio is used, levels follow NHIS
HOMOGAMY=.547 # couples with the same education, ACS 2022 (S21)
PARENTAL=[.58,.16] # adults 18-24 and 25-34 in the parental home, Census 2025 (S22)
