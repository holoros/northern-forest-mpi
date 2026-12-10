#!/usr/bin/env python3
"""Collect the no harvest trajectories of CBM-CFS3, CEM and LANDIS-II from the Track B run folders on Cardinal
(/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208) into results/traj_other_engines_noharvest.csv.
Years are years from the start of each run. Values: CBM aboveground live carbon (TgC); CEM and LANDIS-II aboveground live dry biomass (Tg).
CBM with FVS curves: out/cbm_gated_<ST>/traj_cbm_gated_<ST>.csv (year 0 to 50). CBM with Gompertz curves: out/cbm_af_<ST>/traj_cbm_af_<ST>.csv (first 50 years from 2006;
observed activity to 2019, no harvest from 2020). CEM: cem/<ST>/conv/trajectory.csv. LANDIS-II (Maine): runs/trkB_me_ld/engines/landis/scenarios/trajectory.csv."""
import csv, glob
B = '/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/'
rows = []
for f in sorted(glob.glob(B + 'out/cbm_gated_[A-Z][A-Z]/traj_cbm_gated_*.csv')):
    for r in csv.DictReader(open(f)):
        if r['scenario'] == 'no_harvest' and float(r['year']) <= 50:
            rows.append(('CBM-CFS3 (FVS curves)', r['state'], int(float(r['year'])), float(r['ag_live_TgC']), 'TgC'))
for f in sorted(glob.glob(B + 'out/cbm_af_*/traj_cbm_af_*.csv')):
    y0 = None
    for r in csv.DictReader(open(f)):
        if r['scenario'] != 'no_harvest': continue
        y = int(float(r['year'])); y0 = y if y0 is None else y0
        if y - y0 <= 50: rows.append(('CBM-CFS3 (Gompertz curves)', r['state'], y - y0, float(r['ag_live_TgC']), 'TgC'))
for s in ['ME', 'MI', 'MN', 'NH', 'VT', 'WI']:
    for r in csv.DictReader(open(B + f'cem/{s}/conv/trajectory.csv')):
        if r['scenario'] == 'no_harvest' and r['pool'] == 'ag_live':
            rows.append(('CEM', s, int(float(r['year'])), float(r['value']), 'Tg dry biomass'))
for r in csv.DictReader(open(B + 'runs/trkB_me_ld/engines/landis/scenarios/trajectory.csv')):
    if r['pool'] == 'ag_live' and r['scenario'] == 'no_harvest':
        rows.append(('LANDIS-II', 'ME', int(float(r['year'])), float(r['value']), 'Tg dry biomass'))
w = csv.writer(open('traj_other_engines_noharvest.csv', 'w'))
w.writerow(['engine', 'state', 'years_from_start', 'value', 'unit']); w.writerows(rows)
print(len(rows), 'rows')
