import pandas as pd
A='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/assembled/'
def summ(f,tag):
    d=pd.read_csv(A+f); d=d[(d.s==8)&(d.m==1.0)&~d.climate.str.contains('only')]
    p=d.pivot_table(index=['harvest','year','seed'],columns='climate',values='TgC_foliage')
    ref=p['ref'].groupby(level=[0,1]).agg(['mean','min','max']).loc[(slice(None),[2025,2030,2075,2125]),:].reset_index(); ref.insert(0,'spinup',tag)
    rows=[]
    for c in [x for x in p.columns if x!='ref']:
        e=100*(p[c]-p['ref'])/p['ref']; g=e.groupby(level=[0,1]).agg(['mean','min','max']).loc[(slice(None),[2075,2125]),:].reset_index(); g.insert(0,'climate',c); rows.append(g)
    ef=pd.concat(rows); ef.insert(0,'spinup',tag); return ref,ef
r1,e1=summ('cells_trajectories_spl.csv','SpinupLayers'); r0,e0=summ('cells_trajectories.csv','NoSpinup')
R=pd.concat([r1,r0]).round(2); E=pd.concat([e1,e0]).round(2)
R.to_csv(A+'pnet_reference_spl_vs_nospinup.csv',index=False); E.to_csv(A+'pnet_effects_spl_vs_nospinup.csv',index=False)
print(R.to_string(index=False)); print(E.pivot_table(index=['harvest','year','climate'],columns='spinup',values=['mean','min','max']).to_string())
x=pd.read_csv(A+'eco_total_sums_spl.csv').groupby(['climate','harvest','seed','year']).Tg_biomass.sum()
y=pd.read_csv(A+'cells_trajectories_spl.csv').set_index(['climate','harvest','seed','year']).Tg_biomass
print('second path max rel diff',((x-y)/y).abs().max(),len(x),len(y))
s=pd.read_csv(A+'cells_status_spl.csv'); print(s.complete.sum(),len(s),s.patchF_exits.min(),s.patchF_exits.max(),s.last_time.min())
