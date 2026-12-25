#!/usr/bin/env python3
"""Addendum G3: summaries of the PnET-Succession cells (aggregates only). Input release_pnet/cells_trajectories.csv and cells_status.csv from Cardinal.
Writes pnet_trajectories_summary.csv, pnet_effects_summary.csv, pnet_s8_vs_s4.csv, pnet_status_summary.csv."""
import os, pandas as pd, numpy as np
R = os.path.expanduser('~/perseus_me/tracks/climate/release_pnet')
T = pd.read_csv(f'{R}/cells_trajectories.csv'); S = pd.read_csv(f'{R}/cells_status.csv')
S.groupby(['s', 'm']).agg(cells=('cell', 'size'), complete=('complete', 'sum'), patchF_exits_min=('patchF_exits', 'min'), patchF_exits_max=('patchF_exits', 'max'),
                          nospinup_warnings_max=('nospinup_warnings', 'max')).reset_index().to_csv(f'{R}/pnet_status_summary.csv', index=False)
ok = S[S.complete == 1][['s', 'm', 'climate', 'harvest', 'seed']]; T = T.merge(ok, on=['s', 'm', 'climate', 'harvest', 'seed'])
A = T[T.s == 8]
g = A.groupby(['m', 'harvest', 'climate', 'year']).TgC_foliage.agg(n_seeds='size', TgC_mean='mean', TgC_min='min', TgC_max='max').reset_index()
g.to_csv(f'{R}/pnet_trajectories_summary.csv', index=False, float_format='%.4f')
ref = A[A.climate == 'ref'][['m', 'harvest', 'seed', 'year', 'TgC_foliage']].rename(columns={'TgC_foliage': 'ref'})
E = A[A.climate != 'ref'].merge(ref, on=['m', 'harvest', 'seed', 'year']); E['effect'] = E.TgC_foliage - E.ref; E['pct'] = 100 * E.effect / E.ref
e = E.groupby(['m', 'harvest', 'climate', 'year']).agg(n_seeds=('effect', 'size'), TgC_mean=('TgC_foliage', 'mean'), ref_mean=('ref', 'mean'), effect_mean=('effect', 'mean'),
                                                       effect_min=('effect', 'min'), effect_max=('effect', 'max'), pct_mean=('pct', 'mean')).reset_index()
e.to_csv(f'{R}/pnet_effects_summary.csv', index=False, float_format='%.4f')
c = T[(T.climate == 'ref') & (T.seed == 1234)].pivot_table(index=['m', 'harvest', 'year'], columns='s', values='TgC_foliage').reset_index()
if 4 in c.columns and 8 in c.columns:
    c = c.dropna(subset=[4, 8]); c['pct_diff_s8_vs_s4'] = 100 * (c[8] / c[4] - 1); c = c.rename(columns={4: 'TgC_s4', 8: 'TgC_s8'})
    c.to_csv(f'{R}/pnet_s8_vs_s4.csv', index=False, float_format='%.4f')
    print(c[c.year.isin([2025, 2050, 2075, 2100, 2125])].round(2).to_string(index=False)); print('max abs pct', c.pct_diff_s8_vs_s4.abs().max())
pd.set_option('display.width', 250)
print(g[(g.climate == 'ref') & g.year.isin([2025, 2030, 2035, 2050, 2075, 2100, 2125])].round(1).to_string(index=False))
print(e[e.year.isin([2075, 2125])].round(2).to_string(index=False))
