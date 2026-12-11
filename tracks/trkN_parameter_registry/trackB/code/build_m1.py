from build_common import *
MD = 'CBM-CFS3 (FVS curves)'
VER = 'libcbm 2.10.2; holoros/multimodel-carbon engines/cbm_gated; Cardinal repo copy git HEAD 94ebf44a89a4bfd8f93de08d8f44e141bce1ae77 (HEAD read 2026-12-11, run-time commit not recorded)'
ARM = 'FVS_FIAW_NEW'
AIDB_MD5 = {}
for s in STATES:
    f = '/users/PUOM0008/crsfaaron/cbm_states/states/%s/data/processed/cbm_defaults_%s.db' % (s, s)
    out = ssh('p=$(readlink -f %s); echo $p $(stat -c %%s $p) $(md5sum $p | cut -d" " -f1)' % f).split()
    AIDB_MD5[s] = out; AIDBMD5[s] = out
au = pd.read_csv(S + '/aidb_spatial_unit.csv').set_index('state')
ytab, smap, evsum = [], [], []
AGES = list(range(0, 210, 10))
for st in STATES:
    W = S + '/out/cbm_gated_%s/work_no_harvest/' % st
    cal = json.load(open(W + 'calibration.json'))
    sc = json.load(open(W + 'sit_config.json'))
    mc = sc['mapping_config']
    gy = pd.read_csv(W + 'growth_and_yield.csv'); inv = pd.read_csv(W + 'inventory.csv')
    dt = pd.read_csv(W + 'disturbance_types.csv'); ev = pd.read_csv(W + 'disturbance_events.csv')
    cl = pd.read_csv(W + 'classifiers.csv'); ac = pd.read_csv(W + 'age_classes.csv'); tr = pd.read_csv(W + 'transition_rules.csv')
    spec = json.load(open(S + '/out/cbm_gated_%s/h2pct_spec.json' % st))
    A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, ARM, k.pop('scen', 'ALL'), g, p, v, vt, u, status, src, **k)
    # engine level
    A('engine', 'libcbm_version', '2.10.2', 'categorical', '', 'default', S + '/repo/engines/cbm_gated/engine.yaml', deriv='version_source line of engine.yaml: libcbm 2.10.2 venv', notes='same for every state')
    A('engine', 'carbon_fraction', 0.5, 'numeric', 'Mg C per Mg dry biomass', 'fixed_by_design', S + '/repo/engines/cbm_gated/adapter.py', deriv='CF constant in adapter.py used by the registered scorer to convert Tg C to Tg dry biomass')
    # template and curves
    A('yield_curve', 'template_sit', cal['template'], 'file', '', 'fixed_by_design', W + 'calibration.json', deriv='registered curve cell FVS_FIAW_NEW from the state 2x2 build; SIT growth_and_yield.csv copied from the template', notes='arm name FVS_FIAW_NEW from engine_meta.json (trkB_me)')
    cells = gy[['c1', 'c2']].drop_duplicates()
    for _, r in gy.iterrows():
        d = dict(state=st, forest_type=r.c1, ecoregion=r.c2, owner=r.c3, leading_species=r.leading_species)
        for i in range(21): d['v%d' % i] = r['v%d' % i]
        ytab.append(d)
    A('yield_curve', 'n_yield_strata', len(gy), 'integer', 'strata', 'calibrated', W + 'growth_and_yield.csv', deriv='rows of SIT growth_and_yield.csv: tabulated merchantable volume at age 0 to 200 in 10 yr steps per (forest type group, ecoregion); curves fitted to calibrated FVS projections of FIA conditions per MODEL_DOCUMENTATION',
      fitdata='calibrated FVS projections of FIA conditions (per docs)', detail='detail_cbm_gated_yield_curves_tabulated.csv', notes='tabulated v0..v20 values are in the detail file; Chapman-Richards coefficients are not_recorded below')
    A('yield_curve', 'n_forest_types_ecoregions', '%d forest types x %d ecoregions (%d strata with curves)' % (gy.c1.nunique(), gy.c2.nunique(), len(cells)), 'categorical', '', 'calibrated', W + 'growth_and_yield.csv', detail='detail_cbm_gated_yield_curves_tabulated.csv')
    A('yield_curve', 'curve_age_grid', '0 to 200 yr in 10 yr steps (v0 to v20, AGEID0 to AGEID20)', 'categorical', 'yr', 'fixed_by_design', W + 'age_classes.csv', deriv='age_classes.csv: AGEID0 size 0 then 20 classes of size 10')
    for p in ('b0', 'b1', 'b2'):
        NR(MD, VER, st, ARM, 'ALL', 'yield_curve', 'chapman_richards_' + p, 'numeric', 'm3 ha^-1 (b0)', W + 'growth_and_yield.csv',
           'Chapman-Richards form vol = b0 (1 - exp(-b1 age))^b2 (nlsLM) is in trkC c_fit_sit.R, which runs the registered NCASI builder (md5 af95202619a1353c5d9b31bd0a9fbc61); coefficients per stratum were not found. Looked in: Cardinal ncasi_cem_yield/output/2x2_%s (adapt and bundle logs, gcbm_input_*.db tables), ncasi_cem_yield/sit_yield_in, trackB_20261208 repo; only the tabulated curve values exist in the SIT' % st)
    # classifiers
    A('classifiers', 'forest_type_classifier_values', ';'.join(cl[(cl.classifier_id == 1) & (cl.name != '_CLASSIFIER')].name), 'categorical', '', 'calibrated', W + 'classifiers.csv', deriv='SIT classifier 1 ForestType (FIA forest type group, FT<group code>)')
    A('classifiers', 'ecoregion_classifier_values', ';'.join(cl[(cl.classifier_id == 2) & (cl.name != '_CLASSIFIER')].name), 'categorical', '', 'fixed_by_design', W + 'classifiers.csv', deriv='SIT classifier 2 Ecoregion (EPA level 3 codes)')
    A('classifiers', 'owner_classifier_values', ';'.join(cl[(cl.classifier_id == 3) & (cl.name != '_CLASSIFIER')].name), 'categorical', '', 'fixed_by_design', W + 'classifiers.csv', deriv='SIT classifier 3 Owner, single value')
    A('classifiers', 'age_classes', '%d classes: AGEID0 (size 0) and %d classes of 10 yr' % (len(ac), len(ac) - 1), 'categorical', 'yr', 'fixed_by_design', W + 'age_classes.csv', deriv='inventory age = ceil(STDAGE/10) capped at class 20 (adapter.py build)')
    # species mapping
    for m in mc['species']['species_mapping']:
        smap.append(dict(state=st, user_species=m['user_species'], default_species=m['default_species']))
    A('classifiers', 'forest_type_to_aidb_species', '%d forest types mapped' % len(mc['species']['species_mapping']), 'vector_summary', '', 'default', W + 'sit_config.json', deriv='mapping_config.species in sit_config.json maps each FT to an AIDB species', detail='detail_cbm_gated_species_map.csv')
    # spatial unit and AIDB
    a = au.loc[st]; am = AIDB_MD5[st]
    sp = mc['spatial_units']
    A('aidb', 'aidb_file', am[0], 'file', '', 'default', 'AIDB:' + st, deriv='libcbm default parameter database copy for the state (cbm_defaults_%s.db); path resolved with readlink' % st,
      notes='AIDB md5 %s, %s bytes, read by ssh md5sum on Cardinal; the state AIDB is a libcbm default database with state edits (ME: aidb_edits.csv and aidb_maine_changelog.csv list cloned spatial unit and added matrices); edit content for other states not checked: UNVERIFIED' % (am[2], am[1]))
    A('aidb', 'aidb_md5', am[2], 'categorical', '', 'default', 'AIDB:' + st, deriv='md5sum of the resolved AIDB on Cardinal at 2026-12-11')
    A('aidb', 'spatial_unit_admin_boundary', sp['admin_boundary'], 'categorical', '', 'fixed_by_design', W + 'sit_config.json', deriv='SingleDefaultSpatialUnit mapping in sit_config.json')
    A('aidb', 'spatial_unit_eco_boundary', sp['eco_boundary'], 'categorical', '', 'fixed_by_design', W + 'sit_config.json', deriv='SingleDefaultSpatialUnit mapping in sit_config.json')
    A('aidb', 'spatial_unit_id', int(a.spatial_unit_id), 'integer', '', 'default', 'AIDB:' + st, deriv='AIDB query by admin and eco boundary names (read only sqlite on Cardinal)')
    # spin up
    for k, v in [('hist', 'asbuilt'), ('ri', 1.0), ('lp', 'fia'), ('dom', 'off')]:
        A('spinup', 'spinup_' + k, v, 'numeric' if k == 'ri' else 'categorical', '', 'default', S + '/repo/engines/cbm_common/spinup.py', deriv='cbm_scen.py calls AD.run_sit without a spinup string, so spinup.parse(None) returns DEFAULTS (hist asbuilt, ri 1.0, lp fia, dom off)', notes='with ri 1.0 spinup_parameters returns None and libcbm uses the AIDB defaults of the spatial unit')
    A('spinup', 'aidb_return_interval', int(a.return_interval), 'integer', 'yr', 'default', 'AIDB:' + st, deriv='spinup_parameter of the spatial unit in the AIDB (libcbm default path)')
    A('spinup', 'aidb_min_rotations', int(a.min_rotations), 'integer', 'rotations', 'default', 'AIDB:' + st, deriv='AIDB spinup_parameter')
    A('spinup', 'aidb_max_rotations', int(a.max_rotations), 'integer', 'rotations', 'default', 'AIDB:' + st, deriv='AIDB spinup_parameter')
    hd = sorted(inv.historic_disturbance.astype(str).unique()); lpd = sorted(inv.last_pass_disturbance.astype(str).unique())
    A('spinup', 'inventory_historic_disturbance', ';'.join(hd), 'categorical', '', 'fixed_by_design', W + 'inventory.csv', deriv='distinct values in SIT inventory.csv (DISTNAT = Wildfire)')
    A('spinup', 'inventory_last_pass_disturbance', ';'.join(lpd), 'categorical', '', 'fixed_by_design', W + 'inventory.csv', deriv='distinct values in SIT inventory.csv')
    # inventory and calibration
    A('inventory', 'inventory_area_ha', float(inv.area.sum()), 'numeric', 'ha', 'fixed_by_design', W + 'inventory.csv', deriv='sum of inventory.csv area (FIA EXPNS weighted, aggregated by stratum)', notes='%d inventory rows (forest type x ecoregion x age class)' % len(inv))
    A('inventory', 'aoi_area_ha_calibration_json', cal['aoi_area_ha'], 'numeric', 'ha', 'fixed_by_design', W + 'calibration.json', deriv='aoi_area_ha in calibration.json', notes='differs from inventory.csv sum because strata without a curve are dropped' if abs(cal['aoi_area_ha'] - inv.area.sum()) > 1 else '')
    A('calibration', 'uncalibrated_area_share', cal['uncalibrated_area_share'], 'numeric', 'share', 'fixed_by_design', W + 'calibration.json', deriv='area share in (forest type, ecoregion) strata without a yield curve; limit 0.05 in engine.yaml')
    A('calibration', 'uncalibrated_strata', ';'.join('%s|%s' % tuple(x) for x in cal['uncalibrated_strata']) or 'none', 'categorical', '', 'fixed_by_design', W + 'calibration.json', deriv='calibration.json')
    A('calibration', 'calibrated_flag', bool(cal['calibrated']), 'boolean', '', 'fixed_by_design', W + 'calibration.json', deriv='calibration.json')
    # disturbance rules
    A('disturbance', 'disturbance_types', ';'.join('%s=%s' % (r.id, r['name']) for _, r in dt.iterrows()), 'categorical', '', 'default', W + 'disturbance_types.csv', deriv='SIT disturbance types mapped to AIDB types in sit_config.json (e.g. Clearcut harvesting with salvage)')
    A('disturbance', 'transition_rules_rows', len(tr), 'integer', 'rows', 'default', W + 'transition_rules.csv', deriv='transition_rules.csv has a header only: no transition rules, libcbm defaults apply (age reset by the disturbance matrix)', notes='MODEL_DOCUMENTATION prose mentions a level rule or an age reset rule for harvest; the scenario SIT files carry no transition rule rows: UNVERIFIED which rule the gate arms used')
    A('disturbance', 'template_event_rows', len(ev), 'integer', 'rows', 'fixed_by_design', W + 'disturbance_events.csv', deriv='rows of the no_harvest work SIT events after harvest types moved to year 9999 and the block recurred')
    nh9999 = int((ev.disturbance_year == 9999).sum())
    A('disturbance', 'harvest_events_moved_to_year_9999', nh9999, 'integer', 'rows', 'scenario_setting', W + 'disturbance_events.csv', scen='no_harvest', deriv='adapter.edit_events harvest_mult 0 sets harvest event years to 9999 (registered noharv arm)')
    evh = ev.groupby('disturbance_type').agg(n_rows=('target', 'size'), sum_target_ha=('target', 'sum'), min_year=('disturbance_year', 'min'), max_year=('disturbance_year', 'max')).reset_index()
    for _, r in evh.iterrows(): evsum.append(dict(state=st, scenario='no_harvest', **r.to_dict()))
    ev2 = pd.read_csv(S + '/out/cbm_gated_%s/work_h2pct/disturbance_events.csv' % st)
    evh2 = ev2.groupby('disturbance_type').agg(n_rows=('target', 'size'), sum_target_ha=('target', 'sum'), min_year=('disturbance_year', 'min'), max_year=('disturbance_year', 'max')).reset_index()
    for _, r in evh2.iterrows(): evsum.append(dict(state=st, scenario='h2pct', **r.to_dict()))
    # scenarios
    A('scenario_setting', 'horizon_years', 50, 'integer', 'yr', 'scenario_setting', S + '/scripts/cbm_scen.py', deriv='cbm_scen.py default --years 50; trajectory year is the timestep 0 to 50', notes='calendar start year of the libcbm run is not recorded in the SIT (inventory from the state FIA evaluation); MODEL_DOCUMENTATION says CBM runs 50 years')
    NR(MD, VER, st, ARM, 'ALL', 'scenario_setting', 'start_year_calendar', 'integer', 'yr', S + '/scripts/cbm_scen.py', 'trajectory files index year as timestep since initialization; no calendar year in the SIT files or scripts read')
    A('scenario_setting', 'harvest_multiplier', 0.0, 'numeric', '', 'scenario_setting', S + '/repo/engines/cbm_gated/adapter.py', scen='no_harvest', deriv='edit_events(work, 0.0, years): harvest types to year 9999, non harvest block recurred every span (max event year) to the horizon, natural disturbance kept')
    A('scenario_setting', 'annual_clearcut_area_rate', 0.02, 'numeric', 'fraction of inventory area yr^-1', 'scenario_setting', S + '/scripts/cbm_scen.py', scen='h2pct', deriv='cbm_scen.py --rate default 0.02; annual area events (target_type A, sort_type 3, efficiency 1) years 1 to 50 replacing template harvest events')
    A('scenario_setting', 'annual_target_ha', spec['annual_target_ha'], 'numeric', 'ha yr^-1', 'scenario_setting', S + '/out/cbm_gated_%s/h2pct_spec.json' % st, scen='h2pct', deriv='rate x inventory area of the work SIT', notes='inventory_area_ha in spec %s' % fmt(spec['inventory_area_ha']))
    A('scenario_setting', 'harvest_type_area_shares', ';'.join('%s=%s' % (k, fmt(v)) for k, v in spec['type_shares'].items()), 'vector_summary', 'share', 'scenario_setting', S + '/out/cbm_gated_%s/h2pct_spec.json' % st, scen='h2pct', deriv='share_source: %s' % spec['share_source'], notes='type ids: ' + ';'.join('%s=%s' % (r.id, r['name']) for _, r in dt.iterrows() if r.id in spec['type_shares']))
    A('scenario_setting', 'nonharvest_events_kept', spec['nonharvest_events_kept'], 'integer', 'rows', 'scenario_setting', S + '/out/cbm_gated_%s/h2pct_spec.json' % st, scen='h2pct', deriv='non harvest template events kept and recurred in the h2pct run')
    if st == 'WI': A('scenario_setting', 'template_has_no_disturbance_events', True, 'boolean', '', 'scenario_setting', W + 'disturbance_events.csv', scen='ALL', deriv='disturbance_events.csv has %d rows in the no_harvest work SIT' % len(ev), notes='README of multimodel-carbon states the registered WI template carries no disturbance events: no_harvest in WI has neither harvest nor natural disturbance events' if len(ev) == 0 else 'WI events present: check')
write_detail('detail_cbm_gated_yield_curves_tabulated.csv', pd.DataFrame(ytab))
write_detail('detail_cbm_gated_species_map.csv', pd.DataFrame(smap))
write_detail('detail_cbm_gated_disturbance_events_summary.csv', pd.DataFrame(evsum))
# exclusions and clearcut rerun
summ = pd.read_csv(S + '/trackB_scenario_summary.csv')
for st in ('ME', 'MN'):
    r = summ[(summ.engine == 'cbm_gated') & (summ.state == st) & (summ.scenario == 'h2pct')].iloc[0]
    R(MD, VER, st, ARM, 'h2pct', 'scenario_setting', 'run_excluded_harvest_did_not_apply', True, 'boolean', '', 'scenario_setting', S + '/trackB_scenario_summary.csv',
      deriv='cumulative removals under the 2.0 percent scenario were %s TgC (stand types not clearcut), so the h2pct result is excluded' % fmt(r.cum_removals_TgC), notes='stated in trkD README and trkG README; removals value is a model output given as evidence')
    cc = json.load(open(S + '/out/cbm_gated_cc_%s/h2pct_spec.json' % st))
    A2 = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, 'FVS_FIAW_NEW_clearcut_rerun', k.pop('scen', 'h2pct'), g, p, v, vt, u, status, src, **k)
    A2('scenario_setting', 'annual_clearcut_area_rate', 0.02, 'numeric', 'fraction of inventory area yr^-1', 'scenario_setting', S + '/scripts/cbm_scen_cc.py', deriv='cbm_scen_cc.py: copy of cbm_scen.py with the harvest share branch forced to the clearcut type (if False), so share is DIST01 only')
    A2('scenario_setting', 'harvest_type_area_shares', ';'.join('%s=%s' % (k, fmt(v)) for k, v in cc['type_shares'].items()), 'vector_summary', 'share', 'scenario_setting', S + '/out/cbm_gated_cc_%s/h2pct_spec.json' % st, deriv=cc['share_source'])
    A2('scenario_setting', 'annual_target_ha', cc['annual_target_ha'], 'numeric', 'ha yr^-1', 'scenario_setting', S + '/out/cbm_gated_cc_%s/h2pct_spec.json' % st)
    A2('scenario_setting', 'nonharvest_events_kept', cc['nonharvest_events_kept'], 'integer', 'rows', 'scenario_setting', S + '/out/cbm_gated_cc_%s/h2pct_spec.json' % st)
