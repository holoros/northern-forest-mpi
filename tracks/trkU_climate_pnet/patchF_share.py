import re,rasterio,numpy as np,warnings,pandas as pd
warnings.filterwarnings('ignore')
B='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/'
rows=[]
for tag,d in [('NoSpinup',B+'runs_s8/m1.0/ref_no_harvest_s1234'),('SpinupLayers',B+'runs_s8_spl/m1.0/ref_no_harvest_s1234')]:
    log=open(d+'/Landis-log.txt',errors='ignore').read()
    ex=set(re.findall(r'PATCH-F \w+ exit: community (\d+) age (\d+) target ([\d.E+-]+)',log)); n=log.count('PATCH-F')
    ic=rasterio.open(d+'/initial-communities.tif').read(1); eco=rasterio.open(d+'/ecoregions.tif').read(1); act=np.isin(eco,[58,59,82])
    comm={int(c) for c,_,_ in ex}; cells=int(np.isin(ic,list(comm))[act].sum())
    tgt=sum(float(t)*int((ic[act]==int(c)).sum()) for c,_,t in ex)*270*270*64/1e12
    tot=rasterio.open(d+'/output/biomass/biomass-TotalBiomass-0.tif').read(1)[act].sum()*270.0*270*64/1e12
    rows.append(dict(spinup=tag,log_lines=n,unique_cohorts=len(ex),communities=len(comm),cells=cells,active_cells=int(act.sum()),cell_share_pct=round(100*cells/act.sum(),3),target_Tg_upper=round(tgt,3),year0_Tg=round(tot,2),target_share_pct=round(100*tgt/tot,3)))
o=pd.DataFrame(rows); o.to_csv(B+'assembled/pnet_patchF_share.csv',index=False); print(o.T.to_string())
