"""Addendum D1: PnET monthly climate files (Year Month Tmax Tmin PAR Prec CO2) per ecoregion and scenario.
Reference: PRISM_ME_l3 1991-2020 monthly means, CO2 = mean NH 1991-2020. Scenarios: + ClimateNA Tmax/Tmin deltas, x PPT ratio, CO2 by year."""
import os, sys, numpy as np, pandas as pd, hashlib
H=os.path.expanduser('~'); W=f'{H}/perseus_me/tracks/climate/work/pnet'; O=f'{W}/climate_files'; os.makedirs(O,exist_ok=True)
PR=f'{H}/perseus_me/me_state/v25_L/restricted/landis/cal_in/PRISM_ME_l3.csv'
assert hashlib.md5(open(PR,'rb').read()).hexdigest()=='14a84c9ad5911cac946d768e370dc02a'
p=pd.read_csv(PR); p=p.melt(id_vars=['Year','Month','Variable'],var_name='eco',value_name='v'); p['eco']=p.eco.astype(int)
nm=p.groupby(['Variable','Month','eco']).v.mean().to_dict()
# Deviation DP1: PRISM_ME_l3 maxtemp/mintemp are the monthly mean +/- 5.0 C exactly (diurnal range 10.0 in all 1,080 rows), so Tmax and
# Tmin baselines come from ClimateNA Normal_1991_2020 monthly Tmax and Tmin over the same active cells; precipitation stays PRISM_ME_l3.
nt=pd.read_csv(f'{W}/clim/eco_monthly_tmaxmin.csv'); nt=nt[nt.gcm=='Normal_1991_2020']
for r in nt.itertuples(): nm[({'Tmax':'maxtemp','Tmin':'mintemp'}[r.var],r.month,r.eco)]=r.value
# PAR: HF316 monthly climatology (identical in all zones/years; checked)
hf=pd.read_csv(f'{W}/src_params/hf316/hf316-01/climate_input_files/1_june_2016_cr_currentrcp85_climate.txt',sep=r'\s+')
par=hf.groupby('Month').PAR.agg(['min','max']); assert (par['min']==par['max']).all(); par=par['min']
co2=pd.read_csv(f'{W}/src_params/co2/co2_meinshausen2020_NH_World.csv')
c=co2.set_index(['set','year']).co2_nh_ppm
ref_co2=np.mean([c[('hist',y)] for y in range(1991,2015)]+[c[('ssp245',y)] for y in range(2015,2021)])
def co2y(ssp,y): return c[('hist',y)] if y<2015 else c[(ssp,min(y,2130))]
def write(fn,rows):
    with open(fn,'w') as f:
        f.write('Year\tMonth\tTmax\tTmin\tPAR\tPrec\tCO2\n')
        for r in rows: f.write('\t'.join(str(x) for x in r)+'\n')
ECOS=[58,59,82]; info=[]
for e in ECOS:
    rows=[('1000-2200',m,round(nm[('maxtemp',m,e)],4),round(nm[('mintemp',m,e)],4),par[m],round(nm[('precip',m,e)],4),round(ref_co2,3)) for m in range(1,13)]
    write(f'{O}/clim_ref_{e}.txt',rows)
info.append(dict(scenario='ref',co2_ref=ref_co2))
fs=[f for f in (f'{W}/clim/eco_monthly_tmaxmin.csv',f'{W}/clim/eco_monthly_tmaxmin_w2.csv',f'{W}/clim/eco_monthly_tmaxmin_w3.csv') if os.path.exists(f)]
M=pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates(['gcm','ssp','period','var','month','eco'])
N0=M[M.gcm=='Normal_1991_2020'].set_index(['var','month','eco']).value
dT=M[M.gcm!='Normal_1991_2020'].copy(); dT['normal']=dT.set_index(['var','month','eco']).index.map(N0); dT['delta']=dT.value-dT.normal
need=4*3*2*12*3
if len(dT)<need: print('reference only; Tmax/Tmin deltas incomplete', len(dT), 'of', need); pd.DataFrame(info).to_csv(f'{O}/climate_files_info.csv',index=False); sys.exit(0)
dT.to_csv(f'{W}/clim/deltas_tmaxmin.csv',index=False)
dP=pd.read_csv(f'{H}/perseus_me/tracks/climate/work/c2125/clim/deltas.csv'); dP=dP[dP['var']=='PPT']
MID={'2011_2040':2025.5,'2041_2070':2055.5,'2071_2100':2085.5}
def path(vals,t):  # vals: dict period->value; 0 at 2005.5, linear, held after 2085.5
    xs=[2005.5]+[MID[k] for k in sorted(MID)]; ys=[0.0]+[vals[k] for k in sorted(MID)]
    return float(np.interp(t,xs,ys))
for (g,s),_ in dT.groupby(['gcm','ssp']):
    tag=f"{g.replace('-','').replace('.','')}_{s}"
    for e in ECOS:
        rows=[('1000-2005',m,round(nm[('maxtemp',m,e)],4),round(nm[('mintemp',m,e)],4),par[m],round(nm[('precip',m,e)],4),round(ref_co2,3)) for m in range(1,13)]
        for y in range(2006,2131):
            t=y+0.5
            for m in range(1,13):
                q=lambda v: {r.period:r.delta for r in dT[(dT.gcm==g)&(dT.ssp==s)&(dT['var']==v)&(dT.month==m)&(dT.eco==e)].itertuples()}
                rp={r.period:r.delta-1.0 for r in dP[(dP.gcm==g)&(dP.ssp==s)&(dP.month==m)&(dP.eco==e)].itertuples()}
                tx=nm[('maxtemp',m,e)]+path(q('Tmax'),t); tn=nm[('mintemp',m,e)]+path(q('Tmin'),t); pr=nm[('precip',m,e)]*(1+path(rp,t))
                rows.append((y,m,round(tx,4),round(tn,4),par[m],round(pr,4),round(co2y(s,y),3)))
        write(f'{O}/clim_{tag}_{e}.txt',rows)
    info.append(dict(scenario=tag))
pd.DataFrame(info).to_csv(f'{O}/climate_files_info.csv',index=False)
os.system(f'cd {O} && md5sum *.txt > MD5.txt'); print('DONE')
