#!/usr/bin/env python3
"""Addendum D4 systematic subsample: keep active cells with row mod s == 0 and col mod s == 0 (ecoregions.tif set to 0 elsewhere).
Statewide totals are expanded by s^2 downstream. Usage: subsample.py RUN_DIR s"""
import sys, json, numpy as np, rasterio
run, s = sys.argv[1], int(sys.argv[2]); f = f'{run}/ecoregions.tif'
with rasterio.open(f) as r: a = r.read(1); prof = r.profile
keep = np.zeros_like(a, dtype=bool); keep[::s, ::s] = True
n0 = int(np.isin(a, [58, 59, 82]).sum()); a = np.where(keep, a, 0).astype(a.dtype); n1 = int(np.isin(a, [58, 59, 82]).sum())
with rasterio.open(f, 'w', **prof) as w: w.write(a, 1)
json.dump(dict(s=s, active_full=n0, active_kept=n1, expansion=s * s, kept_share=n1 / n0), open(f'{run}/subsample.json', 'w')); print(n0, n1, n1 * s * s / n0)
