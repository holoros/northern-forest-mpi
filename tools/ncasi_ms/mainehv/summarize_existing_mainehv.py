import pandas as pd, hashlib, os, json
R=os.path.expanduser('~/perseus_me/me_state')
src={'osm':f'{R}/rerun/osm/scenarios/trajectory.csv','acd141':f'{R}/rerun/acd141/scenarios/trajectory.csv',
 'acd143':f'{R}/acd143/release/a3/acd143/scenarios/trajectory.csv','acd143_c1':f'{R}/acd143/release/a3/acd143_c1/scenarios/trajectory.csv'}
rows=[]
for k,p in src.items():
    if not os.path.exists(p): print('missing',k,p); continue
    md=hashlib.md5(open(p,'rb').read()).hexdigest()
    d=pd.read_csv(p,usecols=['scenario','year','pool','value','unit'])
    d=d[d.scenario.isin(['bau','no_harvest'])&d.pool.isin(['ag_live','products'])&d.year.isin([2025,2050,2075])]
    for r in d.itertuples(): rows.append((k,md,r.scenario,r.year,r.pool,r.value,r.unit))
o=pd.DataFrame(rows,columns=['engine','src_md5','scenario','year','pool','value','unit'])
o.to_csv('mainehv_existing_summary_DATA.csv',index=False)
print(o.pivot_table(index=['engine','scenario','pool'],columns='year',values='value').round(1).to_string())
print(o.groupby('engine').src_md5.first().to_string())
