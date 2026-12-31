import pandas as pd
A='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/assembled/'
e=pd.read_csv(A+'eco_total_sums.csv')
e=e[(e.m==1.0)&(e.harvest=='no_harvest')&e.year.isin([2025,2030,2050,2075,2100,2125])&~e.climate.str.contains('only')]
g=e.groupby(['climate','eco','year']).Tg_biomass.mean().unstack()
st=g.sum(level=0) if False else g.groupby(level=0).sum(); st['eco']='all'; g=pd.concat([g.reset_index(),st.reset_index()])
rows=[]
for _,r in g.iterrows():
    for a,b in [(2025,2050),(2030,2050),(2050,2075),(2075,2100),(2100,2125)]:
        rows.append(dict(climate=r.climate,eco=r.eco,period=f'{a}-{b}',net_inc_Tg=r[b]-r[a]))
d=pd.DataFrame(rows); ref=d[d.climate=='ref'].set_index(['eco','period']).net_inc_Tg
d['ref_inc_Tg']=[ref[(x,y)] for x,y in zip(d.eco,d.period)]; d['modifier']=d.net_inc_Tg/d.ref_inc_Tg
d['usable']=(d.ref_inc_Tg>=1.0).astype(int); d=d.round(4); d.to_csv(A+'pnet_net_increment_modifiers_H3.csv',index=False)
print(d[d.climate!='ref'].pivot_table(index=['climate','eco'],columns='period',values='modifier').round(2).to_string())
print(d[d.climate=='ref'].pivot(index='eco',columns='period',values='net_inc_Tg').round(1).to_string())
