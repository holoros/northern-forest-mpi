#!/usr/bin/env python3
"""Addendum D2 (with DP3): FolN multiplier grid on the C2 undisturbed pairs, cross-fitted by county; writes the decision (aggregates only).
Inputs (restricted, server side): work/pnet/restricted/pairs/c2_b25_m{m}/site_values.csv pushed from Cardinal."""
import json, os, glob, numpy as np, pandas as pd
H = os.path.expanduser('~'); W = f'{H}/perseus_me/tracks/climate/work/pnet'; SFX = os.environ.get('PNET_SFX', ''); RS = f'{W}/restricted/pairs' + ('_ns' if SFX == '_ns' else ''); O = f'{W}/release_stage_E' + SFX; os.makedirs(O, exist_ok=True)
CPT = json.load(open(f'{H}/perseus_me/tracks/imf3/release/imf3_meta.json'))
CPT = float(CPT.get('c_pt', CPT.get('foliage_c_pt', 0.933016860922872)))
keys = pd.read_csv(f'{H}/perseus_me/me_state/v25_L/restricted/c2_b25/c2/sites/keys.csv', dtype={'key': str}); keys['key'] = keys.key.str.strip()
pb = pd.read_csv(f'{H}/perseus_me/pairs/me_state_std/pairs_built.csv', dtype={'pair_id': str}); pb['key'] = pb.pair_id.str.strip()
P = keys.merge(pb[['key', 'obs_net', 'COUNTYCD']], on='key', how='inner').dropna(subset=['obs_net'])
def net(fn):
    v = pd.read_csv(fn); a = v[v.year == 0].set_index('site_id').B_gm2; b = v[v.year == 5].set_index('site_id').B_gm2
    return ((b - a) / 5.0 * 0.01 * CPT).rename('pred')   # g m-2 yr-1 -> Mg ha-1 yr-1, foliage factor
GRID = [round(0.6 + 0.1 * i, 1) for i in range(15)]  # addendum E2: grid extended to 2.0
pred = {}
for m in GRID:
    f = f'{RS}/c2_b25_m{m}{SFX}/site_values.csv'
    if os.path.exists(f): pred[m] = P.site_id.map(net(f)).values
missing = [m for m in GRID if m not in pred]
bio = P.site_id.map(net(f'{H}/perseus_me/me_state/v25_L/restricted/c2_b25/c2/site_values.csv')).values
obs = P.obs_net.values; cty = P.COUNTYCD.values; ok = np.isfinite(obs) & np.isfinite(bio)
for m in pred: ok &= np.isfinite(pred[m])
def L(p, s):
    r = p[s].sum() / obs[s].sum()
    return abs(np.log(r)) if r > 0 else np.inf   # a non-positive predicted net sum is an infinite loss
rows = [dict(arm='biomass_succession_B25', mult=np.nan, pairs=int(ok.sum()), net_ratio=bio[ok].sum() / obs[ok].sum(), loss=L(bio, ok))]
for m in sorted(pred): rows.append(dict(arm='pnet_6.0.3', mult=m, pairs=int(ok.sum()), net_ratio=pred[m][ok].sum() / obs[ok].sum(), loss=L(pred[m], ok)))
G = pd.DataFrame(rows); G.to_csv(f'{O}/calibration_grid.csv', index=False, float_format='%.6g'); print(G.to_string())
dec = dict(missing_grid=missing, pairs=int(ok.sum()), counties=int(len(np.unique(cty[ok]))))
if not missing:
    mk, num = {}, 0.0
    for k in np.unique(cty[ok]):
        tr = ok & (cty != k); te = ok & (cty == k)
        mk[int(k)] = min(GRID, key=lambda m: (L(pred[m], tr), m))
        num += pred[mk[int(k)]][te].sum()
    cf_loss = abs(np.log(num / obs[ok].sum())) if num > 0 else np.inf; l1 = L(pred[1.0], ok); mcf = float(np.median(list(mk.values())))
    mcf = min(GRID, key=lambda m: abs(m - mcf))
    edge = mcf in (0.6, 2.0)
    use = mcf if (cf_loss < l1 and not edge) else 1.0
    dec.update(m_by_county=mk, m_cf_median=mcf, cf_loss=cf_loss, loss_m1=l1, edge=edge, m_used=use,
               rule='m_cf if cross-fitted loss < loss at m=1 and m_cf not at a grid edge, else 1.0 (addendum D2)')
json.dump(dec, open(f'{O}/calibration_decision.json', 'w'), indent=1, default=float); print(json.dumps(dec, default=float))
if not missing: open(f'{O}/M_USED', 'w').write(str(dec['m_used']))
