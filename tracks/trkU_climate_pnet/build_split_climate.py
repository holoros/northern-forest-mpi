#!/usr/bin/env python3
"""Addendum H1 climate files, rebuilt from the addendum G files (text, tab separated: Year Month Tmax Tmin PAR Prec CO2).
climonly = scenario file with CO2 set to the reference value in every row.
co2only  = scenario file with Tmax, Tmin, PAR and Prec of every row replaced by the reference monthly values; CO2 kept
           (CO2 is the same for both climate models within a pathway; the MPIESM12HR file is used).
Usage: build_split_climate.py CLIMATE_DIR OUT_DIR ; prints md5 of each file written."""
import sys, hashlib
C, O = sys.argv[1], sys.argv[2]
def rd(n): return open(f'{C}/clim_{n}.txt').read().split('\n')
for e in (58, 59, 82):
    ref = [l.split('\t') for l in rd(f'ref_{e}') if '\t' in l][1:]
    mon = {r[1]: r[2:6] for r in ref}; co2 = ref[0][6]
    for s in ('ssp245', 'ssp585'):
        jobs = {}
        for g in ('MPIESM12HR', 'UKESM10LL'):
            L = rd(f'{g}_{s}_{e}')
            jobs[f'{g}_{s}_climonly_{e}'] = '\n'.join(l if ('\t' not in l or l.startswith('Year')) else '\t'.join(l.split('\t')[:6] + [co2]) for l in L)
            if g == 'MPIESM12HR':
                jobs[f'{s}_co2only_{e}'] = '\n'.join(l if ('\t' not in l or l.startswith('Year')) else '\t'.join(l.split('\t')[:2] + mon[l.split('\t')[1]] + [l.split('\t')[6]]) for l in L)
        for n, t in jobs.items():
            open(f'{O}/clim_{n}.txt', 'w').write(t); print(hashlib.md5(t.encode()).hexdigest(), f'clim_{n}.txt')
