#!/usr/bin/env python3
"""Addendum E1 trace: give every active cell its own initial-community map code (the layout of the pair builds, which initialize).
Cohorts per cell are unchanged, so no biomass is added or dropped. Usage: uniq_ic.py RUN_DIR"""
import sys, json, numpy as np, pandas as pd, rasterio
run = sys.argv[1]
with rasterio.open(f'{run}/ecoregions.tif') as r: eco = r.read(1)
with rasterio.open(f'{run}/initial-communities.tif') as r: ic = r.read(1); prof = r.profile
act = np.isin(eco, [58, 59, 82]); old = ic[act].astype(np.int64)
ics = pd.read_csv(f'{run}/initial-communities.csv'); have = set(ics.MapCode)
new = np.arange(1, act.sum() + 1, dtype=np.int64)
out = np.zeros(ic.shape, dtype=np.int32); out[act] = new
m = pd.DataFrame(dict(MapCode_old=old, MapCode=new)).merge(ics.rename(columns={'MapCode': 'MapCode_old'}), on='MapCode_old', how='left')
empty = int(m.SpeciesName.isna().groupby(m.MapCode).all().sum()); m = m.dropna(subset=['SpeciesName'])
m['CohortAge'] = m.CohortAge.astype(int); m['CohortBiomass'] = m.CohortBiomass.astype(int)
b0 = float(pd.Series(old).map(ics.groupby('MapCode').CohortBiomass.sum()).fillna(0).sum()); b1 = float(m.CohortBiomass.sum())
m[['MapCode', 'SpeciesName', 'CohortAge', 'CohortBiomass']].to_csv(f'{run}/initial-communities.csv', index=False)
prof.update(dtype='int32', nodata=None, compress='deflate')
with rasterio.open(f'{run}/initial-communities.tif', 'w', **prof) as w: w.write(out, 1)
d = dict(active=int(act.sum()), communities_before=int(len(np.unique(old))), communities_after=int(act.sum()), cells_without_cohorts=empty, biomass_sum_before=b0, biomass_sum_after=b1)
json.dump(d, open(f'{run}/uniq_ic.json', 'w')); print(d)
