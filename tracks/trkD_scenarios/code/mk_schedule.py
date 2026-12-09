#!/usr/bin/env python3
"""Harvest schedule for HCM2: 2.0 pct per yr of forest area = 20 pct of area per 10 yr cycle, cuts at cycle starts 2010..2090 (cycles 2..10).
Stands have equal area (state forest area / frame stands). Draw each cycle: eligible = not reserved (RESERVCD 1), no entry in the previous 2 cycles (20 yr re-entry),
NOH basal area at cycle start >= 11.5 m2/ha (50 ft2/ac). Weighted draw without replacement, weight = M1 predicted P(any harvest) (Efraimidis-Spirakis keys), seed 20261208+cycle+state offset.
Type: final with prob M1 P(final | any), else partial; removal fraction = state median observed volume ratio by type (harvest_pairs). Prescription ThinDBH >= 5 in, proportional, FVS efficiency = that fraction."""
import pandas as pd, numpy as np, sys
HERE='/home/aaron/jobs/tech_report_20261208/trackC'
sc=pd.read_csv(f'{HERE}/m1_scores_frame.csv',dtype={'STAND_ID':str}); rr=pd.read_csv(f'{HERE}/removal_ratio_state_choice.csv').set_index(['state','choice']).eff
TARGET=0.20; MINBA=11.5; summ=[]
for si,s in enumerate(sys.argv[1:] or ['ME','NH','VT','MI','WI','MN']):
    f=sc[sc.state==s].reset_index(drop=True); N=len(f)
    L=pd.read_csv(f'{HERE}/out/NOH_recal/{s}/long_{s}.csv',usecols=['stand_id','year','ba_m2ha_post']); ba=L.pivot(index='stand_id',columns='year',values='ba_m2ha_post').reindex(f.STAND_ID)
    last={i:-99 for i in range(N)}; rows=[]
    for c in range(2,11):
        yr=2000+10*(c-1); stocked=(ba[yr].values>=MINBA)
        elig=np.array([(f.RESERVCD[i]!=1) and stocked[i] and (c-last[i]>=3) for i in range(N)])
        k=int(round(TARGET*N)); idx=np.where(elig)[0]; rng=np.random.default_rng(20261208+100*si+c)
        w=np.clip(f.p_any.values[idx],1e-6,None); keys=rng.random(len(idx))**(1.0/w); pick=idx[np.argsort(-keys)[:k]]
        for i in pick:
            fin=rng.random()<f.p_fin[i]; ch='Final' if fin else 'Partial'; rows.append((f.STAND_ID[i],c,ch,round(float(rr[(s,ch)]),4))); last[i]=c
        summ.append((s,yr,N,k,len(idx),len(pick)))
    pd.DataFrame(rows,columns=['STAND_ID','cycle','type','eff']).to_csv(f'{HERE}/schedule_{s}.csv',index=False)
    print(s,'scheduled entries',len(rows),'stands cut at least once',len({r[0] for r in rows}))
pd.DataFrame(summ,columns=['state','cycle_year','n_stands','target_n','eligible_n','scheduled_n']).to_csv(f'{HERE}/schedule_summary.csv',mode='a' if len(sys.argv)>1 else 'w',header=not len(sys.argv)>1 or not __import__('os').path.exists(f'{HERE}/schedule_summary.csv'),index=False)
