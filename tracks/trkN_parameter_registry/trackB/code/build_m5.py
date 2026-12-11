from build_common import *
MD = 'FIA yield curves'
VER = 'holoros/multimodel-carbon engines/fia_curves (yc_project.R, port of ycx_canonical_ci_fiadb.R); Cardinal repo copy git HEAD 94ebf44a89a4bfd8f93de08d8f44e141bce1ae77 (read 2026-12-11)'
ARM = 'trkB_nohv_only_2026-12-09'
FC = S + '/fc/'
yp = S + '/repo/engines/fia_curves/yc_project.R'
ENG = S + '/repo/engines/fia_curves/engine.yaml'
SCN = S + '/repo/config/scenarios/trkB_nohv_only_2026-12-09.yml'
fits_all = []
shares = pd.read_csv(FC + 'fia_mgmt_shares_bystate.csv').set_index('state')
csi = pd.read_csv(FC + 'config/csi_states_ext.csv').set_index('state')
beta = open(FC + 'config/ycx_beta.txt').read().split()[0]
for st in STATES:
    f = pd.read_csv(FC + 'ycx_%s_hybrid_fits.csv' % st); f.insert(0, 'state', st); fits_all.append(f)
    yc = pd.read_csv(S + '/out/fia_curves_fix_%s/yc_nohv.csv' % st); y25 = yc[yc.year == 2025].iloc[0]
    aoi = json.load(open(S + '/runs/trkB_fc_%s/aoi/aoi_ext.json' % st.lower()))
    A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, ARM, k.pop('scen', 'no_harvest'), g, p, v, vt, u, status, src, **k)
    fp = FC + 'ycx_%s_hybrid_fits.csv' % st
    cell = f[(f.scope == 'cell') & (f.response == 'carbon_lbac')]; cellb = f[(f.scope == 'cell') & (f.response == 'agb_tonac')]; stt = f[f.scope == 'state']
    A('yield_curve', 'n_cell_curves_carbon', len(cell), 'integer', 'cells', 'calibrated', fp, fitdata='FIA conditions of the state (in sample), cells = forest type group x province x owner', deriv='rows scope cell response carbon_lbac in ycx_%s_hybrid_fits.csv' % st, detail='detail_fia_curves_cell_fits.csv', notes='biomass (agb_tonac) cell curves: %d; state level rows: %d' % (len(cellb), len(stt)))
    A('yield_curve', 'cells_fitted_share', float(y25.cells_fitted_share), 'numeric', 'share of conditions', 'calibrated', S + '/out/fia_curves_fix_%s/yc_nohv.csv' % st, deriv='share of membership conditions whose cell has a carbon curve; others use the state fallback curve (yc_project.R cells_fitted)', notes='engine.yaml min_cells_fitted_share 0.9' + ('; below the 0.9 minimum' if float(y25.cells_fitted_share) < 0.9 else ''))
    A('yield_curve', 'n_conditions', int(y25.n_conditions), 'integer', 'conditions', 'fixed_by_design', S + '/out/fia_curves_fix_%s/yc_nohv.csv' % st, deriv='membership conditions used (aggregate count, no ids)')
    for resp in ('carbon_lbac', 'agb_tonac'):
        r = stt[stt.response == resp]
        if len(r) == 0: continue
        r = r.iloc[0]
        for k, u in (('A', 'lb C ac^-1 (carbon_lbac) or ton ac^-1 (agb_tonac)'), ('k', 'yr^-1'), ('p', ''), ('d', 'yr^-1'), ('Astar', 'yr')):
            A('yield_curve', 'state_fallback_%s_%s' % (resp, k), float(r[k]) if k != 'Astar' else float(r[k]), 'numeric', u, 'calibrated', fp, fitdata='FIA conditions of the state', nfit=int(r.n_plots), deriv='hybrid curve hyb(age) = A (1 - exp(-k age))^p exp(-d max(0, age - Astar)); state row of fits file (scope state)', detail='detail_fia_curves_cell_fits.csv')
    A('area', 'design_area_ha', float(aoi['forest_area_ha']), 'numeric', 'ha', 'fixed_by_design', S + '/runs/trkB_fc_%s/aoi/aoi_ext.json' % st.lower(), deriv='forest_area_ha of the AOI bundle; yc_project.R area_mode design; used as --design_area_ha', notes='total area_ha %s' % fmt(aoi['area_ha']))
    A('area', 'fia_2024_target_stock_Tg', float(aoi['target_stock_tg']), 'numeric', 'Tg dry biomass', 'fixed_by_design', S + '/runs/trkB_fc_%s/aoi/aoi_ext.json' % st.lower(), deriv='target_stock_tg in aoi_ext.json (FIA 2024 evaluation)')
    sb = float(y25.mmt_biomass_mean) / float(aoi['target_stock_tg']); sc_ = float(y25.mmt_agc_mean) / (0.5 * float(aoi['target_stock_tg']))
    A('start', 'start_share_of_2024_stock_biomass', sb, 'numeric', 'ratio', 'fixed_by_design', S + '/out/fia_curves_fix_%s/yc_nohv.csv' % st, deriv='2025 mmt_biomass_mean divided by target_stock_tg; derived here, not a file value', notes='addendum 2026-12-09 states 2025 starts are 68 to 79 percent of the 2024 FIA aboveground stock (carbon as 0.5 of biomass); carbon based ratio %s' % fmt(sc_))
    A('start', 'start_share_of_2024_stock_carbon', sc_, 'numeric', 'ratio', 'fixed_by_design', S + '/out/fia_curves_fix_%s/yc_nohv.csv' % st, deriv='2025 mmt_agc_mean divided by (0.5 x target_stock_tg); derived here')
    sh = shares.loc[st]
    A('management_share', 'harvested_share', float(sh.harvested_share), 'numeric', 'share', 'calibrated', FC + 'fia_mgmt_shares_bystate.csv', fitdata='FIA condition treatment history (n %d)' % int(sh.n), deriv='fia_mgmt_shares_bystate.csv; phi = min(harvested_share x multiplier, 1 - reserved_share), multiplier 0 in no_harvest so no effect here')
    A('management_share', 'reserved_share', float(sh.reserved_share), 'numeric', 'share', 'calibrated', FC + 'fia_mgmt_shares_bystate.csv', fitdata='FIA condition reserved status', deriv='fia_mgmt_shares_bystate.csv')
    cr = csi.loc[st]
    A('climate', 'csi_2030_2060_2090', '%s;%s;%s (%s)' % (fmt(cr.csi_2030), fmt(cr.csi_2060), fmt(cr.csi_2090), cr.domain), 'vector_summary', '', 'default', FC + 'config/csi_states_ext.csv', deriv='climate suitability index inputs; multiplier pm = 1 + scale_rcp x beta x (CSI(t)/CSI_2030 - 1) with scale_rcp 0, so pm = 1', notes='not active in this run')
A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, 'ALL', ARM, k.pop('scen', 'ALL'), g, p, v, vt, u, status, src, **k)
A('constants', 'curve_form', 'hyb(age) = A (1 - exp(-k age))^p exp(-d max(0, age - Astar))', 'categorical', '', 'fixed_by_design', yp, deriv='hyb function in yc_project.R')
for k, v, u, dv in (('START', 2025, 'yr', 'start year'), ('STEP', 5, 'yr', 'output step'), ('REGEN_AGE', 5, 'yr', 'age after clearcut regeneration'), ('HORIZON', 50, 'yr', '--horizon 50 in trkB_fc_fix_job.slurm (script default 100)')):
    A('scenario_setting', k.lower(), v, 'integer', u, 'scenario_setting', yp, scen='no_harvest', deriv='%s in yc_project.R; %s' % (k, dv))
A('scenario_setting', 'end_year', 2075, 'integer', 'yr', 'scenario_setting', S + '/out/fia_curves_fix_ME/yc_nohv.csv', scen='no_harvest', deriv='last year in yc_nohv.csv (2025 + 50)')
A('constants', 'LBAC_TO_MGHA', 0.00045359237 * 2.4710538, 'numeric', 'Mg ha^-1 per lb ac^-1', 'fixed_by_design', yp, deriv='0.00045359237 * 2.4710538 in yc_project.R')
A('constants', 'TONAC_TO_MGHA', 2.2417, 'numeric', 'Mg ha^-1 per ton ac^-1', 'fixed_by_design', yp, deriv='constant in yc_project.R')
A('area', 'area_mode', 'design', 'categorical', '', 'fixed_by_design', ENG, deriv='engine.yaml area_mode design; --area_mode design in trkB_fc_fix_job.slurm (the study used fia_anchor for ME and MN)', notes='fia_anchor file tg_agc ME 221.4, MN 197.4 not used here')
A('owner_regimes', 'default_regime', 'NIPF', 'categorical', '', 'scenario_setting', SCN, scen='ALL', deriv='owner_regimes default in trkB_nohv_only_2026-12-09.yml (carried from the frozen set)')
for nm, t in (('Industrial', 'type clearcut, R 45 yr'), ('NIPF', 'type partial, E 20 yr, f 0.30'), ('State', 'type partial, E 25 yr, f 0.25'), ('Public-Other', 'type partial, E 30 yr, f 0.15')):
    A('owner_regimes', 'regime_' + nm.replace('-', '_'), t, 'categorical', '', 'scenario_setting', SCN, scen='ALL', deriv='owner_regimes in the scenario yml; required key (the first attempt without owner_regimes and scale_rcp failed in all six states)', notes='regimes act only through the harvest branch; weight phi = 0 in no_harvest')
A('scenario_setting', 'scale_rcp', 0.0, 'numeric', '', 'scenario_setting', SCN, scen='no_harvest', deriv='climate baseline scale_rcp 0.0')
A('scenario_setting', 'climate', 'baseline (aliases not_modeled, none, current)', 'categorical', '', 'scenario_setting', SCN, scen='no_harvest')
A('scenario_setting', 'harvest_multiplier', 0.0, 'numeric', '', 'scenario_setting', SCN, scen='no_harvest', deriv='management id no_harvest harvest_multiplier 0.0')
A('climate', 'beta', float(beta), 'numeric', '', 'calibrated', FC + 'config/ycx_beta.txt', deriv='ycx_beta.txt first line (default 0.45 in yc_project.R if non finite)', notes='no effect with scale_rcp 0')
R(MD, VER, 'ALL', ARM, 'h2pct', 'scenario_setting', 'h2pct_run', 'not applicable: regime share engine has no annual area rule; no_harvest only', 'categorical', '', 'scenario_setting', S + '/repo/config/scenarios/h2pct_scenarios_2026-12-09.yml' if False else S + '/repo/config/scenarios/h2pct_scenarios_2026-12-08.yml', deriv='engine_rule fia_curves: not applicable; excluded', notes='h2pct run excluded')
write_detail('detail_fia_curves_cell_fits.csv', pd.concat(fits_all))
