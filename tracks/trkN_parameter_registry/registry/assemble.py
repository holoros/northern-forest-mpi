import csv, collections, sys
cols=None; rows=[]
for t in ['trackA','trackB']:
    with open(f'{t}/rows_{t}.csv',newline='') as f:
        r=csv.DictReader(f)
        if cols is None: cols=r.fieldnames
        assert r.fieldnames==cols,(t,r.fieldnames)
        rows+=list(r)
valid={'default','calibrated','fixed_by_design','scenario_setting','not_recorded'}
bad=[x for x in rows if x['status'] not in valid]
dash=[x for x in rows if any(('—' in v or '–' in v) for v in x.values())]
print('rows',len(rows),'bad status',len(bad),'dash',len(dash))
with open('parameter_registry.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)
c=collections.Counter((x['model'],x['state']) for x in rows)
ms=collections.defaultdict(dict)
for (m,s),n in c.items(): ms[m][s]=n
for m,d in sorted(ms.items()): print(m,dict(sorted(d.items())))
print(collections.Counter(x['status'] for x in rows))
