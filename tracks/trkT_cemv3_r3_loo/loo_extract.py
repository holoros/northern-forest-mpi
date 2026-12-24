# Leave-one-out ensemble table from sens_scores.csv (CEM v3 basis). Aggregates only.
import pandas as pd, glob, os
old = pd.read_csv(os.path.expanduser('~/perseus_me/tracks/ncasi_ms/sens_20261115/ensemble_leave_one_out.csv'))
R = []
for f in sorted(glob.glob('scores/*/sens_scores.csv')):
    d = pd.read_csv(f); st = d.state.iloc[0]; L = d[d.run == 'loo'].set_index('row')
    b = L.loc['E_state']
    for r in L.index:
        if r.startswith('E_state_wo_'):
            x = L.loc[r]
            R.append(dict(state=st, left_out=r[11:], base_E_state_MPI=b.MPI, base_E_state_lo95=b.MPI_lo95, base_E_state_hi95=b.MPI_hi95,
                          loo_MPI=x.MPI, loo_lo95=x.MPI_lo95, loo_hi95=x.MPI_hi95, loo_tier=x.tier, loo_coverage=x.coverage, drop=b.MPI - x.MPI))
n = pd.DataFrame(R); n.to_csv('ensemble_leave_one_out_cemv3.csv', index=False, float_format='%.6g')
old['drop'] = old.base_E_state_MPI - old.loo_MPI
m = n.merge(old[['state', 'left_out', 'loo_MPI', 'drop']], on=['state', 'left_out'], how='outer', suffixes=('', '_old'))
print('rows new', len(n), 'old', len(old), 'unmatched', int(m.loo_MPI.isna().sum() + m.loo_MPI_old.isna().sum()))
print('max abs loo_MPI change', round((m.loo_MPI - m.loo_MPI_old).abs().max(), 3))
for lab, t in (('new', n), ('old', old)):
    g = t.loc[t.groupby('state')['drop'].idxmax(), ['state', 'left_out', 'drop']]
    print(lab, 'largest drop by state:', [(a, b, round(c, 2)) for a, b, c in g.values], 'range', round(g['drop'].min(), 2), round(g['drop'].max(), 2))
