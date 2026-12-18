"""Register existing Maine bau/no_harvest scenario outputs (OSM, FVS-ACD 14.1, 14.3) and derive the comparison table.
Path A: pandas pivot. Path B: plain csv module. Row shuffle test: shuffled source rows must give identical values."""
import pandas as pd, csv, hashlib, os, sys, random
R=os.path.expanduser('~/perseus_me/me_state')
SRC={'osm':f'{R}/rerun/osm/scenarios','acd141':f'{R}/rerun/acd141/scenarios','acd143_c1':f'{R}/acd143/release/a3/acd143_c1/scenarios'}
md=lambda p: hashlib.md5(open(p,'rb').read()).hexdigest()
reg=[]
for e,d in SRC.items():
    for f in sorted(os.listdir(d)): reg.append((e,os.path.join(d,f).replace(os.path.expanduser('~'),'~'),md(os.path.join(d,f)),os.path.getsize(os.path.join(d,f))))
pd.DataFrame(reg,columns=['engine','file','md5','bytes']).to_csv('mainehv_registry_DATA.csv',index=False)
YRS=[2025,2050,2075]
def pathA(df):
    d=df[df.scenario.isin(['bau','no_harvest'])&df.year.isin(YRS)]
    return {(r.scenario,r.year,r.pool):r.value for r in d.itertuples()}
def pathB(p):
    out={}
    for r in csv.DictReader(open(p)):
        if r['scenario'] in('bau','no_harvest') and int(r['year']) in YRS: out[(r['scenario'],int(r['year']),r['pool'])]=float(r['value'])
    return out
rows=[];maxdiff=0
for e,d in SRC.items():
    p=d+'/trajectory.csv'; df=pd.read_csv(p)
    A=pathA(df); B=pathB(p)
    sh=df.sample(frac=1,random_state=7); S=pathA(sh)
    assert A.keys()==B.keys()==S.keys()
    maxdiff=max(maxdiff,max(abs(A[k]-B[k]) for k in A),max(abs(A[k]-S[k]) for k in A))
    for sc in ['bau','no_harvest']:
        s0=A[(sc,2025,'ag_live')]
        for y in YRS:
            rows.append(dict(engine=e,scenario=sc,year=y,ag_live_Tg=A[(sc,y,'ag_live')],change_vs_2025_pct=100*(A[(sc,y,'ag_live')]/s0-1),removed_cum_Tg=A[(sc,y,'products')]))
t=pd.DataFrame(rows)
for e in t.engine.unique():
    for y in YRS:
        b=t[(t.engine==e)&(t.scenario=='bau')&(t.year==y)].ag_live_Tg.iloc[0]; n=t[(t.engine==e)&(t.scenario=='no_harvest')&(t.year==y)].ag_live_Tg.iloc[0]
        t.loc[(t.engine==e)&(t.year==y),'nohv_minus_bau_Tg']=n-b
t.round(3).to_csv('mainehv_table_DATA.csv',index=False)
print(t.round(1).to_string()); print('max diff path A vs B vs shuffle:',maxdiff)
