#!/usr/bin/env python3
"""Addendum I and J: statewide trajectories from the SpinupLayers PnET-Succession cells in runs_s8_spl (aggregates only; adapted from assemble_cellsG.py, whose folder description below is replaced by runs_s8_spl).
For every cell folder under runs_s8/m*/ and runs_s4/m*/: sum of biomass-TotalBiomass-{t}.tif over active cells, expanded by s^2.
Tg biomass = sum(g m-2) x 270 m x 270 m x s^2 / 1e12; Tg C = Tg x 0.5 x c_pt (0.933016860922872, IMF convention).
Output: cells_trajectories_spl.csv, cells_status_spl.csv in perseus_pnet2125/assembled."""
import os, glob, re, warnings, numpy as np, pandas as pd, rasterio
warnings.filterwarnings('ignore')
B = '/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125'; O = f'{B}/assembled'; os.makedirs(O, exist_ok=True)
CPT = 0.933016860922872; rows = []; stat = []
for s in (8,):
    for d in sorted(glob.glob(f'{B}/runs_s{s}_spl/m*/*')):
        m = float(os.path.basename(os.path.dirname(d))[1:]); name = os.path.basename(d)
        k = re.match(r'(.+)_(bau_fia_matched|no_harvest)_s(\d+)$', name); clim, harv, seed = k.group(1), k.group(2), int(k.group(3))
        log = open(f'{d}/Landis-log.txt', errors='ignore').read() if os.path.exists(f'{d}/Landis-log.txt') else ''
        done = 'Model run is complete' in log
        stat.append(dict(s=s, m=m, cell=name, climate=clim, harvest=harv, seed=seed, complete=int(done), patchF_exits=log.count('PATCH-F'),
                         nospinup_warnings=log.count('could not initialize'), last_time=max([int(x) for x in re.findall(r'Current time: (\d+)', log)] or [0])))
        with rasterio.open(f'{d}/ecoregions.tif') as r: act = np.isin(r.read(1), [58, 59, 82])
        for f in glob.glob(f'{d}/output/biomass/biomass-TotalBiomass-*.tif'):
            t = int(re.search(r'-(\d+)\.tif$', f).group(1))
            with rasterio.open(f) as r: a = r.read(1).astype('float64')
            tg = a[act].sum() * 270.0 * 270.0 * s * s / 1e12
            rows.append(dict(s=s, m=m, climate=clim, harvest=harv, seed=seed, year=2025 + t, active_cells=int(act.sum()), Tg_biomass=tg, TgC_foliage=tg * 0.5 * CPT))
T = pd.DataFrame(rows).sort_values(['s', 'm', 'harvest', 'climate', 'seed', 'year']); T.to_csv(f'{O}/cells_trajectories_spl.csv', index=False, float_format='%.6f')
S = pd.DataFrame(stat); S.to_csv(f'{O}/cells_status_spl.csv', index=False)
print(S.groupby(['s', 'm']).agg(cells=('cell', 'size'), complete=('complete', 'sum'), exits_min=('patchF_exits', 'min'), exits_max=('patchF_exits', 'max'), last_min=('last_time', 'min')).to_string())
print('rows', len(T))
