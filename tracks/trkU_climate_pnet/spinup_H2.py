import rasterio,warnings,pandas as pd
warnings.filterwarnings('ignore')
T='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/'
cells={'NoSpinup':T+'runs_s8/m1.0/ref_no_harvest_s1234','SpinupLayersRescale':T+'timing/checkH_ref_no_harvest_10y_s8_SpinupLayersRescale','SpinupLayers':T+'timing/checkH_ref_no_harvest_10y_s8_SpinupLayers'}
rows=[]
for k,d in cells.items():
    log=open(d+'/Landis-log.txt',errors='ignore').read()
    r=dict(option=k,complete=int('Model run is complete' in log),patchF_exits=log.count('PATCH-F'))
    for t in (0,5,10):
        a=rasterio.open(d+f'/output/biomass/biomass-TotalBiomass-{t}.tif').read(1).astype('float64')
        r[f'Tg_biomass_y{t}']=round(a.sum()*270*270*64/1e12,2)
    rows.append(r)
o=pd.DataFrame(rows); o.to_csv(T+'assembled/pnet_spinup_H2.csv',index=False); print(o.to_string(index=False))
