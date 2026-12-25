#!/usr/bin/env python3
"""DP2: cells whose initial community holds only HICK (no PnET parameters) are set inactive (ecoregion 0) in DIR/ecoregions.tif.
Usage: fix_hick.py DIR ORIGINAL_IC_CSV. Writes DIR/hick_only.json (codes, cells)."""
import sys, json, numpy as np, pandas as pd, rasterio
d, ic0 = sys.argv[1:3]; ic = pd.read_csv(ic0); g = ic.groupby('MapCode').SpeciesName.apply(set)
ho = [int(k) for k, v in g.items() if v == {'HICK'}]
with rasterio.open(f'{d}/initial-communities.tif') as r: m = r.read(1)
with rasterio.open(f'{d}/ecoregions.tif') as r: e = r.read(1); prof = r.profile
hit = np.isin(m, ho) & (e > 0); n = int(hit.sum())
if n:
    e = np.where(hit, 0, e).astype(e.dtype)
    with rasterio.open(f'{d}/ecoregions.tif', 'w', **prof) as w: w.write(e, 1)
json.dump(dict(hick_only_codes=ho, cells_set_inactive=n), open(f'{d}/hick_only.json', 'w')); print('hick-only', ho, 'cells', n)
