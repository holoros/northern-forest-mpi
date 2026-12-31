import pandas as pd
A='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/assembled/'
C=0.5*0.933016860922872
d=pd.read_csv(A+'cells_trajectories_spl.csv')
d=d[(d.s==8)&(d.m==1.0)&(d.seed==1234)&d.year.isin([2075,2125])]
p=d.pivot_table(index=['harvest','year'],columns='climate',values='Tg_biomass')*C
rows=[]
for (h,y),r in p.iterrows():
    for g in ['MPIESM12HR','UKESM10LL']:
        for s in ['ssp245','ssp585']:
            ref=r['ref'];f=r[f'{g}_{s}'];cl=r[f'{g}_{s}_climonly'];co=r[f'{s}_co2only']
            e=lambda x:100*(x-ref)/ref
            rows.append(dict(harvest=h,year=y,gcm=g,ssp=s,ref_TgC=ref,full_TgC=f,climonly_TgC=cl,co2only_TgC=co,
              full_eff_TgC=f-ref,climonly_eff_TgC=cl-ref,co2only_eff_TgC=co-ref,full_pct=e(f),climonly_pct=e(cl),co2only_pct=e(co),residual_pp=e(f)-e(cl)-e(co)))
o=pd.DataFrame(rows).round(3); o.to_csv(A+'pnet_split_J.csv',index=False)
print(o.drop(columns=['full_TgC','climonly_TgC','co2only_TgC']).to_string(index=False))
