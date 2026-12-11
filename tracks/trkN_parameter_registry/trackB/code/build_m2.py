from build_common import *
MD = 'CBM-CFS3 (Gompertz curves)'
VER = 'libcbm 2.10.2; holoros/multimodel-carbon engines/cbm_af (American Forests method, Papa et al. 2023); Cardinal repo copy git HEAD 94ebf44a89a4bfd8f93de08d8f44e141bce1ae77 (read 2026-12-11; run-time commit not recorded)'
ARM = 'papa2023'
summ = pd.read_csv(S + '/trackB_scenario_summary.csv')
fits_all, act_all, v2b_all = [], [], []
PRE = S + '/repo/engines/cbm_af/presets/'
def parse_preset(path):
    t = open(path).read()
    d = {}
    d['targets'] = re.findall(r'\[(FED|SC|PRI|\w+), (\w+), (\d+)\]', t[t.find('targets:'):t.find('windows_by_ft')])
    d['systems'] = re.findall(r'^\s+(\w+): \{matrix: ([^,]+), removal: ([\d.]+), kind: (\w+)\}', t, re.M)
    d['windows'] = []
    for m in re.finditer(r'^\s+(\d+): \{(.*)\}\s*$', t, re.M):
        for k, a, b in re.findall(r'(\w+): \[(\d+), (\d+)\]', m.group(2)): d['windows'].append((m.group(1), k, a, b))
    nat = t[t.find('natural:'):t.find('luc:')]
    d['natural'] = re.findall(r'\[([^,\[\]]+), ([\d.]+), ([^\]]+)\]', nat)
    d['luc'] = re.search(r'luc: \{(.*)\}', t).group(1)
    d['pub'] = re.search(r'published: \{(.*)\}', t).group(1) if 'published:' in t else ''
    d['evalid'] = re.search(r'^evalid: (\d+)', t, re.M).group(1); d['evalid_grm'] = re.search(r'^evalid_grm: (\d+)', t, re.M).group(1)
    d['owners'] = re.search(r'owners: (\{.*\})', t).group(1); d['target_type'] = re.search(r'target_type: (\w+)', t).group(1)
    d['species'] = re.search(r'species_from_gated_sit: (.*)', t).group(1)
    d['unit'] = re.search(r'spatial_unit: (\{.*\})', t).group(1)
    return d
# ME preset absent
for st in STATES:
    if st in ('MI', 'MN', 'WI'): continue
    NR(MD, VER, st, ARM, 'ALL', 'engine', 'preset', 'file', '', S + '/repo/engines/cbm_af/engine.yaml',
       ('No preset and no run output for ME. engine.yaml calibrated_states lists WI, MN, MI, MD, PA and presets/ holds MD, MI, MN, PA, WI; MODEL_DOCUMENTATION and trackA_facts say presets ME, MI, WI, MN (file value recorded: no ME preset; Cardinal out/ has only cbm_af_MI, cbm_af_MN, cbm_af_WI; runs/trkB_me/engines holds only cbm_gated). NH and VT have no preset' if st == 'ME' else 'No preset and no run output (no NH or VT preset per trackA_facts and engine.yaml)'))
for st in ('MI', 'MN', 'WI'):
    B = S + '/out/cbm_af_%s/build_h2pct/' % st
    Dg = B + 'diag/'
    meta = json.load(open(B + 'sit/meta.json')); rm = json.load(open(S + '/out/cbm_af_%s/h2pct/run_meta.json' % st)); rn = json.load(open(S + '/out/cbm_af_%s/no_harvest/run_meta.json' % st))
    spec = json.load(open(S + '/out/cbm_af_%s/h2pct_spec.json' % st)); pre = PRE + st + '.yaml'; P = parse_preset(pre)
    A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, ARM, k.pop('scen', 'ALL'), g, p, v, vt, u, status, src, **k)
    A('engine', 'libcbm_version', '2.10.2', 'categorical', '', 'default', S + '/repo/engines/cbm_gated/engine.yaml', deriv='libcbm 2.10.2 venv named in engine.yaml of cbm_gated and the cbm_af host venv path (same venv)')
    A('engine', 'preset_file', os.path.basename(pre), 'file', '', 'fixed_by_design', pre, deriv='presets/%s.yaml includes _common_lake.yaml' % st, notes='Lake States presets are a reconstruction of the published configuration (MODEL_DOCUMENTATION); activity is as printed in the state report tables')
    A('inventory', 'evalid', int(P['evalid']), 'integer', '', 'fixed_by_design', pre, deriv='preset evalid (2019 current evaluation)')
    A('inventory', 'evalid_grm', int(P['evalid_grm']), 'integer', '', 'fixed_by_design', pre)
    A('inventory', 'n_plots_in_evaluation', meta['inventory']['plots'], 'integer', 'plots', 'fixed_by_design', B + 'sit/meta.json', deriv='aggregate count only', notes='forest conditions %s' % meta['inventory']['forest_conditions'])
    A('inventory', 'forest_area_ha', meta['forest_area_ha'], 'numeric', 'ha', 'fixed_by_design', B + 'sit/meta.json', deriv='sum of FIA forest condition area in the evaluation')
    A('inventory', 'nonforest_placeholder_area_ha', meta['nf_area_ha'], 'numeric', 'ha', 'fixed_by_design', B + 'sit/meta.json', deriv='NF placeholder records for forest gain')
    A('inventory', 'inventory_year_range', '%s to %s (measyear %s to %s)' % (meta['inventory']['invyr'][0], meta['inventory']['invyr'][1], meta['inventory']['measyear'][0], meta['inventory']['measyear'][1]), 'categorical', '', 'fixed_by_design', B + 'sit/meta.json')
    A('engine', 'classifiers', ';'.join(rm['CLS']), 'categorical', '', 'fixed_by_design', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='UNIT, OWN, RES, FTG, STK (stocking class K1 to K5), THIN; AS3 and AS4 of the AF mirror amendment')
    A('engine', 'age_class_size', 5, 'integer', 'yr', 'fixed_by_design', B + 'sit/age_classes.csv', deriv='age_classes.csv: AGEID1 onwards size 5')
    A('aidb', 'aidb_file', rm['aidb'], 'file', '', 'default', 'AIDB:' + st if st in AIDBMD5 else S + '/aidb_spatial_unit.csv', deriv='aidb path in run_meta.json')
    A('aidb', 'spatial_unit_id', rm['spatial_unit_id'], 'integer', '', 'default', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='run_meta.json spatial_unit_id', notes='preset spatial_unit %s' % P['unit'])
    sp = rm['spinup'] if isinstance(rm.get('spinup'), dict) else {}
    for k in ('hist', 'ri', 'lp', 'dom'):
        A('spinup', 'spinup_' + k, sp[k], 'numeric' if k == 'ri' else 'categorical', '', 'default', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='run_meta.json spinup (label %s); hist asbuilt means Wildfire historic disturbance as built (AS13); lp fia = last pass from FIA' % rm.get('spinup_label'), notes='no_harvest run_meta has the same spinup' if rn.get('spinup') == rm.get('spinup') else 'no_harvest spinup differs: ' + str(rn.get('spinup')))
    A('spinup', 'rollback_years', rm['rollback_years'], 'integer', 'yr', 'default', S + '/repo/engines/cbm_af/cbm_af/build.py', deriv='inventory rolled back 13 yr to 2007 (preset default rollback_years 13); negative ages reassigned from the disturbance age distribution (AS5)')
    A('spinup', 'historic_disturbance_id', rm['wf_id'], 'categorical', '', 'default', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='wf_id Wildfire (DNAT)')
    A('spinup', 'last_pass_clearcut_id', rm['cc_id'], 'categorical', '', 'default', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='cc_id AF last pass clearcut (LPCC)')
    h = rm['hist_fia']; A('spinup', 'hist_fia_by_ftg', 'LPCC %d groups; DNAT %d groups' % (sum(1 for v in h.values() if v == 'LPCC'), sum(1 for v in h.values() if v == 'DNAT')), 'vector_summary', '', 'calibrated', Dg + 'hist_fia.csv', deriv='FIADB cutting area vs fire area by forest type group (diag/hist_fia.csv); computed in the build but only used when spinup hist=fia (run used asbuilt)', notes='UNVERIFIED which groups the run actually used for the last pass; by group values in run_meta.json hist_fia')
    d = rm['dom_fia']; A('spinup', 'dom_fia_densities', 'down_dead %s; litter %s; standing_dead %s Mg C ha^-1' % (fmt(d['down_dead']), fmt(d['litter']), fmt(d['standing_dead'])), 'vector_summary', 'Mg C ha^-1', 'calibrated', Dg + 'dom_targets.csv', deriv='FIADB COND attributes of the 2019 evaluation; applied only with spinup dom=fia, the run used dom=off', notes='not applied in these runs')
    A('engine', 'model_start_year', rm['start_year'], 'integer', 'yr', 'fixed_by_design', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st, deriv='start_year 2007; run_meta n_steps 94 to end_year 2100', notes='MODEL_DOCUMENTATION says the output horizon is 2006 to 2100; the run_meta and METHODS.md say 2007 to 2100 (94 annual steps). File value recorded')
    A('engine', 'model_end_year', rm['end_year'], 'integer', 'yr', 'fixed_by_design', S + '/out/cbm_af_%s/h2pct/run_meta.json' % st)
    # Gompertz
    fit = pd.read_csv(Dg + 'curve_fits.csv'); fit.insert(0, 'state', st); fits_all.append(fit)
    cd = pd.read_csv(Dg + 'curve_diag.csv'); ratio = cd[cd.FTG == 'ALL'].ratio_curve_to_fia_net.iloc[0]
    lv = fit.level.value_counts().to_dict()
    A('yield_curve', 'gompertz_form', 'y = alpha * exp(-beta * exp(-k * t)), merchantable volume (VOLCFNET live trees) on stand age t, by forest type group (FTG) x stocking class (STK)', 'categorical', 'm3 ha^-1', 'fixed_by_design', S + '/repo/engines/cbm_af/METHODS.md', deriv='METHODS.md equation S1 of Papa et al. 2023; bounded NLS fits in build.py (AS6 to AS9)')
    A('yield_curve', 'n_gompertz_curves', len(fit), 'integer', 'curves', 'calibrated', Dg + 'curve_fits.csv', fitdata='FIA conditions of the state 2019 evaluation (curves for rare cells use fallback levels)', deriv='rows of diag/curve_fits.csv (FTG x STK)', detail='detail_cbm_af_gompertz_fits.csv', notes='levels: ' + ';'.join('%s=%d' % kv for kv in sorted(lv.items())))
    A('yield_curve', 'curve_to_fia_net_volume_ratio_state', ratio, 'numeric', 'ratio', 'calibrated', Dg + 'curve_diag.csv', deriv='curve implied volume over FIA net volume, row ALL of curve_diag.csv', detail='detail_cbm_af_gompertz_fits.csv')
    A('yield_curve', 'min_n_for_cell_fit', 30, 'integer', 'conditions', 'fixed_by_design', S + '/repo/engines/cbm_af/cbm_af/build.py', deriv='p.setdefault min_n 30; cells with fewer conditions fall back (cell_state, cell_region, ftg_state, stk_state, region_all)')
    A('yield_curve', 'pilli_post_thinning_p', 0.30, 'numeric', '', 'default', S + '/repo/engines/cbm_af/cbm_af/build.py', deriv='default pilli dict p 0.30 (preset does not override)', notes='V_T(t) = V(t) + p V(A) (1 - b^(t - A)), Eq S2')
    A('yield_curve', 'pilli_post_thinning_years_95', 30, 'integer', 'yr', 'default', S + '/repo/engines/cbm_af/cbm_af/build.py', deriv='default years_95 30; b = 0.05^(1/30) = %s' % fmt(0.05 ** (1 / 30)))
    A('yield_curve', 'thin_age_default', 40, 'integer', 'yr', 'default', S + '/repo/engines/cbm_af/cbm_af/build.py', deriv='default when no harvest window by FTG; otherwise thin age A is the mean window midpoint (thin_age_A column of curve_fits.csv)')
    v2b = pd.read_csv(Dg + 'v2b_calibration.csv'); v2b.insert(0, 'state', st); v2b_all.append(v2b)
    A('yield_curve', 'volume_to_biomass_fits', '%d rows: bm = a vol^b by FTG' % len(v2b), 'vector_summary', '', 'calibrated', Dg + 'v2b_calibration.csv', fitdata='FIADB volume and biomass by forest type group', deriv='diag/v2b_calibration.csv; applied as volume transform through the libcbm Boudewyn routine (AS11, AS12)', detail='detail_cbm_af_vol_to_biomass.csv')
    # activity presets
    for o, sy, n in P['targets']: act_all.append(dict(state=st, kind='target_tC_per_yr', owner=o, system=sy, ftg='', a=n, b='', note='merchantable C target per year'))
    for sy, mx, rem, kd in P['systems']: act_all.append(dict(state=st, kind='system_matrix', owner='', system=sy, ftg='', a=rem, b=kd, note=mx))
    for ft, sy, a_, b_ in P['windows']: act_all.append(dict(state=st, kind='age_window_by_ft', owner='', system=sy, ftg=ft, a=a_, b=b_, note='FIA forest type code; age window'))
    for nm, ac_, srcn in P['natural']: act_all.append(dict(state=st, kind='natural_disturbance_ac_per_yr', owner='', system=nm, ftg='', a=ac_, b='', note=srcn))
    act_all.append(dict(state=st, kind='land_use_change', owner='', system='', ftg='', a=P['luc'], b='', note='acres per yr gain and loss'))
    A('activity', 'harvest_targets_n', len(P['targets']), 'integer', 'targets', 'fixed_by_design', pre, deriv='printed state report Table 1 average annual removals 2007 to 2019 (tC per yr) by owner and system; held to 2100', detail='detail_cbm_af_preset_activity.csv', notes='sum of printed targets %s tC per yr; owners %s; target_type %s' % (sum(int(x[2]) for x in P['targets']), P['owners'], P['target_type']))
    A('activity', 'harvest_systems', ';'.join('%s=%s (removal %s, %s)' % (s_, m_, r_, k_) for s_, m_, r_, k_ in P['systems']), 'vector_summary', '', 'fixed_by_design', pre, deriv='preset harvest.systems', detail='detail_cbm_af_preset_activity.csv')
    A('activity', 'natural_disturbance_and_luc', '%d natural disturbance rows; luc %s' % (len(P['natural']), P['luc']), 'vector_summary', 'ac yr^-1', 'fixed_by_design', pre, deriv='preset natural and luc rows (acres per yr)', detail='detail_cbm_af_preset_activity.csv')
    rc = pd.read_csv(Dg + 'removals_check.csv').iloc[0]
    if pd.notna(rc.ratio_printed_to_fia): A('activity', 'printed_to_fia_removals_ratio', float(rc.ratio_printed_to_fia), 'numeric', 'ratio', 'calibrated', Dg + 'removals_check.csv', deriv='printed harvest merchantable C over FIA GRM removals for the state')
    else: NR(MD, VER, st, ARM, 'ALL', 'activity', 'printed_to_fia_removals_ratio', 'numeric', 'ratio', Dg + 'removals_check.csv', 'ratio and printed harvest columns are blank in removals_check.csv for %s (FIA removals %s tC per yr only)' % (st, fmt(float(rc.fia_removals_merchC_tC_yr))))
    # scenarios
    A('scenario_setting', 'observed_activity_period', '2007 to 2019 printed averages (BAU) then scenario rules 2020 to 2100', 'categorical', '', 'scenario_setting', S + '/scripts/cbm_af_scen.py', scen='ALL', deriv='cbm_af_scen.py docstring and g0 = 2020 - start_year + 1 = %d' % spec['first_step'])
    A('scenario_setting', 'no_harvest_gate_start_year', 2020, 'integer', 'yr', 'scenario_setting', S + '/scripts/cbm_af_scen.py', scen='no_harvest', deriv='R.main(..., "gate", gate_start=2020, gate_years=n - g0 + 1): no harvest events from 2020 to the end of the horizon; natural disturbance and land use change continue per the gate mode', notes='gate_years = %d' % (rm['n_years'] - spec['first_step'] + 1))
    A('scenario_setting', 'annual_clearcut_area_rate', 0.02, 'numeric', 'fraction of forest area yr^-1', 'scenario_setting', S + '/scripts/cbm_af_scen.py', scen='h2pct', deriv='--rate default 0.02; H_clearcut only; replaces printed harvest events from year index 14 (2020) to 2100', notes='clearcut rather than the printed system mix')
    A('scenario_setting', 'annual_target_ha', spec['annual_target_ha'], 'numeric', 'ha yr^-1', 'scenario_setting', S + '/out/cbm_af_%s/h2pct_spec.json' % st, scen='h2pct', deriv='rate x forest area %s ha (non forest placeholder excluded), split by FTG area share' % fmt(spec['forest_area_ha']))
    A('scenario_setting', 'h2pct_first_step_and_years', '%s; %s' % (spec['first_step'], spec['years']), 'categorical', '', 'scenario_setting', S + '/out/cbm_af_%s/h2pct_spec.json' % st, scen='h2pct', deriv='sort_type %s, target_type A, efficiency 1' % spec['sort_type'])
    r1 = summ[(summ.engine == 'cbm_af') & (summ.state == st) & (summ.scenario == 'no_harvest')].iloc[0]
    A('scenario_setting', 'no_harvest_cumulative_removals_TgC', float(r1.cum_removals_TgC), 'numeric', 'Tg C', 'scenario_setting', S + '/trackB_scenario_summary.csv', scen='no_harvest', deriv='model output given as evidence', notes='no harvest run records removals, unexplained (addendum 2026-12-09: 21 to 35 TgC in MI, MN, WI)')
write_detail('detail_cbm_af_gompertz_fits.csv', pd.concat(fits_all))
write_detail('detail_cbm_af_preset_activity.csv', pd.DataFrame(act_all))
write_detail('detail_cbm_af_vol_to_biomass.csv', pd.concat(v2b_all))
