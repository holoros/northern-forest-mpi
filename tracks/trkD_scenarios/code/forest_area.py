import pandas as pd
D='/home/aaron/fia_data/fiadb_frozen_20261127/'; rows=[]
for s in ['ME','NH','VT','MI','WI','MN']:
    ev=pd.read_csv(D+f'{s}_POP_EVAL.csv',usecols=['CN','EVALID','END_INVYR']); et=pd.read_csv(D+f'{s}_POP_EVAL_TYP.csv',usecols=['EVAL_CN','EVAL_TYP'])
    ev=ev.merge(et,left_on='CN',right_on='EVAL_CN'); ev=ev[ev.EVAL_TYP=='EXPCURR'].sort_values('END_INVYR'); e=ev.EVALID.iloc[-1]
    a=pd.read_csv(D+f'{s}_POP_PLOT_STRATUM_ASSGN.csv',usecols=['PLT_CN','STRATUM_CN','EVALID']); a=a[a.EVALID==e]
    st=pd.read_csv(D+f'{s}_POP_STRATUM.csv',usecols=['CN','EXPNS','ADJ_FACTOR_SUBP'])
    c=pd.read_csv(D+f'{s}_COND.csv',usecols=['PLT_CN','CONDPROP_UNADJ','COND_STATUS_CD']); c=c[c.COND_STATUS_CD==1].groupby('PLT_CN').CONDPROP_UNADJ.sum().reset_index()
    m=a.merge(st,left_on='STRATUM_CN',right_on='CN').merge(c,on='PLT_CN'); ac=(m.EXPNS*m.ADJ_FACTOR_SUBP*m.CONDPROP_UNADJ).sum()
    n=len(pd.read_csv(f'/home/aaron/jobs/mike_scenarios_20261207/inputs/{s}/frame.csv'))
    rows.append((s,e,round(ac*0.404686/1e6,3),n,round(ac*0.404686/n,1)))
    print(rows[-1])
pd.DataFrame(rows,columns=['state','evalid','forest_area_Mha','n_frame_stands','ha_per_stand']).to_csv('state_forest_area.csv',index=False)
