#!/usr/bin/env python3
"""Addendum H follow-on (track 2): aboveground biomass by ecoregion, all species together and year (SpinupLayers cells) for every complete s = 8 cell (aggregates only).
Sum over active cells of each species biomass map by ecoregion code; Tg = sum(g m-2) x 270 x 270 x 64 / 1e12. Output assembled/eco_total_sums_spl.csv."""
import os, glob, re, warnings, numpy as np, pandas as pd, rasterio
warnings.filterwarnings('ignore')
B = '/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125'; rows = []
for d in sorted(glob.glob(B + '/runs_s8_spl/m*/*')):
    if 'Model run is complete' not in open(d + '/Landis-log.txt', errors='ignore').read(): continue
    m = float(os.path.basename(os.path.dirname(d))[1:]); name = os.path.basename(d)
    k = re.match(r'(.+)_(bau_fia_matched|no_harvest)_s(\d+)$', name); clim, harv, seed = k.group(1), k.group(2), int(k.group(3))
    with rasterio.open(d + '/ecoregions.tif') as r: eco = r.read(1)
    masks = {e: eco == e for e in (58, 59, 82)}
    for f in glob.glob(d + '/output/biomass/biomass-TotalBiomass-*.tif'):
        q = re.search(r'biomass-(.+)-(\d+)\.tif$', os.path.basename(f)); sp, t = q.group(1), int(q.group(2))
        if sp != 'TotalBiomass': continue
        with rasterio.open(f) as r: a = r.read(1).astype('float64')
        for e, mk in masks.items():
            rows.append(dict(m=m, climate=clim, harvest=harv, seed=seed, eco=e, species=sp, year=2025 + t, cells=int(mk.sum()), Tg_biomass=a[mk].sum() * 270.0 * 270.0 * 64 / 1e12))
T = pd.DataFrame(rows).sort_values(['m', 'harvest', 'climate', 'seed', 'eco', 'species', 'year'])
os.makedirs(B + '/assembled', exist_ok=True); T.to_csv(B + '/assembled/eco_total_sums_spl.csv', index=False, float_format='%.6f'); print('rows', len(T), 'cells', T.groupby(['m', 'harvest', 'climate', 'seed']).ngroups)
