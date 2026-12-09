import pandas as pd, sys
D='/home/aaron/fia_data/fiadb_frozen_20261127/'
for s in ['ME','NH','VT','MI','WI','MN']:
    f=pd.read_csv(f'/home/aaron/jobs/mike_scenarios_20261207/inputs/{s}/frame.csv')
    ev=pd.read_csv(D+f'{s}_POP_EVAL.csv',usecols=['CN','EVALID','END_INVYR','EVAL_DESCR']); et=pd.read_csv(D+f'{s}_POP_EVAL_TYP.csv',usecols=['EVAL_CN','EVAL_TYP'])
    ev=ev.merge(et,left_on='CN',right_on='EVAL_CN'); ev=ev[ev.EVAL_TYP=='EXPCURR'].sort_values('END_INVYR')
    a=pd.read_csv(D+f'{s}_POP_PLOT_STRATUM_ASSGN.csv',usecols=['PLT_CN','STRATUM_CN','EVALID'])
    st=pd.read_csv(D+f'{s}_POP_STRATUM.csv',usecols=['CN','EXPNS','EVALID'])
    out=[]
    for e in ev.EVALID.tail(3):
        aa=a[a.EVALID==e]; print(s,e,'frame in eval',round(f.PLT_CN.isin(aa.PLT_CN).mean(),3),'plots',len(aa))
    ee=ev.EVALID.iloc[-1]; aa=a[a.EVALID==ee].merge(st[['CN','EXPNS']],left_on='STRATUM_CN',right_on='CN'); m=f.merge(aa[['PLT_CN','EXPNS']],on='PLT_CN',how='left')
    print(s,'latest',ee,'match',m.EXPNS.notna().mean().round(3),'sum EXPNS ac Mha',round(m.EXPNS.sum()*0.4047/1e6,2),'mean',round(m.EXPNS.mean(),0))
