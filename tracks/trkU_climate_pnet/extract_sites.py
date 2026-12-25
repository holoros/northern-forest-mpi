#!/usr/bin/env python3
"""Per-site total biomass (g m-2) at years 0 and 5 of a PnET pair run (Output Biomass TotalBiomass maps). Orientation (direct or
row-reversed, as found in track I) chosen by the smaller year-0 absolute difference to the built IC (site_ic_check B0); the year-0
difference is reported, not repaired (SpinupLayersRescale need not reproduce the integers exactly). No gross growth (no ANPP map)."""
import sys, glob, re, json, numpy as np, pandas as pd, rasterio
run, bld, out = sys.argv[1:4]
sc = pd.read_csv(f'{bld}/site_cells.csv'); chk = pd.read_csv(f'{bld}/site_ic_check.csv'); B0 = sc.site_id.map(dict(zip(chk.site_id, chk.B0))).values.astype(float)
rd = lambda f: rasterio.open(f).read(1).astype(float)
m0 = rd(f'{run}/output/biomass/biomass-TotalBiomass-0.tif'); r, c = sc['row'].values - 1, sc['col'].values - 1
d_dir = np.abs(m0[r, c] - B0).sum(); d_rev = np.abs(m0[m0.shape[0] - 1 - r, c] - B0).sum()
rr = (m0.shape[0] - 1 - r) if d_rev <= d_dir else r
rows = []
for f in sorted(glob.glob(f'{run}/output/biomass/biomass-TotalBiomass-*.tif')):
    t = int(re.search(r'-(\d+)\.tif$', f).group(1)); b = rd(f)[rr, c]
    rows += [dict(site_id=s, year=t, B_gm2=v, ANPP_gm2yr=np.nan) for s, v in zip(sc.site_id, b)]
pd.DataFrame(rows).to_csv(out, index=False)
y0 = rd(f'{run}/output/biomass/biomass-TotalBiomass-0.tif')[rr, c]
info = dict(sites=len(sc), orientation='reversed' if d_rev <= d_dir else 'direct', year0_sum_ratio=float(y0.sum() / B0.sum()),
            year0_exact_sites=int((y0 == B0).sum()), year0_max_abs_rel=float(np.max(np.abs(y0 - B0) / np.maximum(B0, 1))))
json.dump(info, open(out.replace('.csv', '_year0.json'), 'w'), indent=1); print(info)
