"""Writes data/fig2_components_v5b.csv: the Figure 2 component table on the CEM v3 basis.
Input: tracks/trkT_cemv3_r3_loo/fig2_components_cemv3.csv (s2_components_cemv3.py output, six states) and data/fig1_scorecard_v5b.csv.
Same column transform as tools/s6_fig2_combine.py. usage: make_fig2_components_v5b.py WORK_CSV SCORECARD_V5B_CSV OLD_FIG2_CSV OUT_CSV"""
import sys
import pandas as pd
work, score, old, out = sys.argv[1:5]
a = pd.read_csv(old); d = pd.read_csv(work)
f1 = pd.read_csv(score)[['state', 'model', 'in_headline_scorecard', 'is_ensemble', 'MPI', 'P1', 'P4_C5net']]
d = d.merge(f1, on=['state', 'model'], how='left', validate='many_to_one')
d = d.rename(columns={'ratio': 'ratio_model_over_obs', 'lo95': 'lo95_scorer_draws', 'hi95': 'hi95_scorer_draws', 'ratio_pairboot': 'ratio_model_over_obs_pairboot'})
d['used_in_multistate_MPI'] = ((d.component == 'C2_uncut') & d.P1.notna()) | ((d.component == 'C5_cut') & d.P4_C5net.notna() & (d.quantity == 'net_growth'))
d.loc[d.path != 'scorer_draws', 'used_in_multistate_MPI'] = False
d['basis'] = d.path.map({'scorer_draws': 'multistate (rule set a, common basis), CEM v3 engine',
                         'landis_b25_post_scoring': 'NCASI B25 LANDIS C5 slot written after the r4 multistate scores; not in the multistate MPI'})
assert d.basis.notna().all() and d.is_ensemble.notna().all()
d['units_note'] = a.units_note.unique()[0]
d[list(a.columns)].to_csv(out, index=False)
print(len(d), 'rows ->', out)
