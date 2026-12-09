#!/usr/bin/env python3
"""State-by-year totals (equal-area stands, ha per stand from state_forest_area.csv), harvest QA, md5s. Runs on whatever scenario/arm outputs exist."""
import pandas as pd, numpy as np, os, glob, hashlib, json
HERE='/home/aaron/jobs/tech_report_20261208/trackC'; A=pd.read_csv(f'{HERE}/state_forest_area.csv').set_index('state')
tabs=[]; qa=[]
for d in sorted(glob.glob(f'{HERE}/out/*_*')):
    scen,arm=os.path.basename(d).split('_')
    for s in A.index:
        p=f'{d}/{s}/long_{s}.csv'
        if not os.path.exists(p): continue
        L=pd.read_csv(p).drop_duplicates(['stand_id','year']); ha=A.ha_per_stand[s]; N=int(A.n_frame_stands[s]); area=A.forest_area_Mha[s]*1e6
        R=pd.read_csv(f'{d}/{s}/runlog_{s}.csv').drop_duplicates('stand_id')
        g=L.groupby('year'); T=pd.DataFrame({'n_stands':g.stand_id.nunique(),'vol_total_Mm3':g.vol_total_m3ha_post.sum()*ha/1e6,'vol_merch_Mm3':g.vol_merch_m3ha_post.sum()*ha/1e6,
            'ba_m2ha_mean':g.ba_m2ha_post.mean(),'tpa_ha_mean':g.tpa_ha_post.mean(),'removed_vol_total_Mm3':g.removed_vol_total_m3ha.sum()*ha/1e6,
            'removed_vol_merch_Mm3':g.removed_vol_merch_m3ha.sum()*ha/1e6,'area_cut_pct':g.apply(lambda x:(x.removed_vol_total_m3ha>0).sum()*ha/area*100)}).reset_index()
        T.insert(0,'state',s); T.insert(1,'arm',arm); T.insert(2,'scenario',scen); tabs.append(T)
        cut=L[L.removed_vol_total_m3ha>0]; yrs=T[(T.year>=2010)&(T.year<=2090)]
        qa.append(dict(state=s,arm=arm,scenario=scen,frame_stands=N,stands_done=L.stand_id.nunique(),runs_rc_nonzero=int((R.rc!=0).sum()),runs_error_lines=int((R.n_error_lines>0).sum()),
            stands_lt11_rows=int((R.n_summary_rows<11).sum()),null_stands=N-L.stand_id.nunique(),mean_area_cut_pct_per_decade_2010_2090=round(yrs.area_cut_pct.mean(),2),
            annualized_pct_per_yr=round(yrs.area_cut_pct.mean()/10,3),vol_2100_Mm3=round(float(T.vol_total_Mm3.iloc[-1]),1),vol_2000_Mm3=round(float(T.vol_total_Mm3.iloc[0]),1)))
if tabs:
    pd.concat(tabs).round(4).to_csv(f'{HERE}/state_by_year_totals.csv',index=False); pd.DataFrame(qa).to_csv(f'{HERE}/qa_summary.csv',index=False); print(pd.DataFrame(qa).to_string(index=False))
md={os.path.basename(f):hashlib.md5(open(f,'rb').read()).hexdigest() for f in sorted(glob.glob(f'{HERE}/state_by_year_totals.csv')+glob.glob(f'{HERE}/qa_summary.csv')+glob.glob(f'{HERE}/schedule_*.csv')+glob.glob(f'{HERE}/out/*/*/long_*.csv'))}
json.dump(md,open(f'{HERE}/md5s.json','w'),indent=1)
