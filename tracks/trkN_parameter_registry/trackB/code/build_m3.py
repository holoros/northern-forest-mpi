from build_common import *
MD = 'CEM'
ENG = 'engine_fix2 (Cardinal /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/cem/engine_fix2) run through holoros/fia-cem-maine adapter in multimodel-carbon engines/cem; module md5s 00_config 026a9152777b11274e6a27c2c6cf5080, 02_cem_matching 866202996b71821b750f207198c7c4c8, 03_harvest_choice eebe1b625676118a0bf79a3050ff959d, 06_projection_engine 3aa24c74b22e0d4858a7e38876ac0fd3, run_projection 976d836b63d4241be840b422a14b26ac'
VER = ENG
C = S + '/cem/ME/runs/h2pct/'
cfg = C + 'R/00_config.R'
ARM = 'engine_fix2'
sc = pd.read_csv(C + 'config/state_constants.csv')
ME = dict(dT_2099_rcp45=2.5, dT_2099_rcp85=4.5, fire_baseline_per_cycle=0.005, sdimax_default_english=440, sbw_relevance='full', terminal_age=120)
rowsc = []
UNITS = dict(dT_2099_rcp45='deg C', dT_2099_rcp85='deg C', fire_baseline_per_cycle='probability per 5 yr cycle', sdimax_default_english='trees per acre', sbw_relevance='', terminal_age='yr')
for st in STATES:
    r = sc[sc.state == st]
    has = len(r) == 1
    for k, dv in ME.items():
        v = r.iloc[0][k] if has else dv
        rowsc.append(dict(state=st, constant=k, value=v, source='state_constants.csv row' if has else 'ME fallback (hardcoded me_default in get_state_constants)'))
        vt = 'categorical' if k == 'sbw_relevance' else 'numeric'
        if has and st == 'ME':
            R(MD, VER, st, ARM, 'ALL', 'state_constants', k, v, vt, UNITS[k], 'default', C + 'config/state_constants.csv', deriv='row ME of config/state_constants.csv (Maine reference values)', detail='detail_cem_state_constants.csv')
        elif has:
            R(MD, VER, st, ARM, 'ALL', 'state_constants', k, v, vt, UNITS[k], 'calibrated', C + 'config/state_constants.csv', default=dv, deriv='row %s of config/state_constants.csv (set from literature notes in the file, not fitted)' % st, detail='detail_cem_state_constants.csv', notes='status calibrated used for a state specific value that differs from the Maine default; value taken from NCA5 and agency notes in the notes column, not estimated in this project')
        else:
            R(MD, VER, st, ARM, 'ALL', 'state_constants', k, v, vt, UNITS[k], 'default', C + 'R/06_projection_engine.R', deriv='state_constants.csv has no row for %s (rows: %s); get_state_constants falls back to the hardcoded Maine values' % (st, ';'.join(sc.state)), detail='detail_cem_state_constants.csv', notes='Maine fallback; the fallback warning is not shown in the filtered run logs, derived from code and the file contents (fallback in R/06_projection_engine.R lines 125 to 160 of engine_fix2)')
write_detail('detail_cem_state_constants.csv', pd.DataFrame(rowsc))
# config constants (engine wide)
A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, 'ALL', ARM, k.pop('scen', 'ALL'), g, p, v, vt, u, status, src, **k)
A('matching', 'cem_iterations', 3, 'integer', '', 'default', C + 'R/02_cem_matching.R', deriv='three iterations fine, medium, coarse (cem_match_iteration for iteration 1 to 3); unmatched subjects pass to the next')
A('matching', 'match_vars_config', 'CONDPROP_C;OWNGRPCD;FORTYPCD;STDORGCD;SITECLCD;STDAGE_C;BA_C', 'categorical', '', 'default', cfg, deriv='CONFIG$cem$match_vars in R/00_config.R', notes='the key built in R/02_cem_matching.R build_cem_key also includes cem_ecoregion (EPA L3 via us_l3code, coarsened by level) and cem_prod only when use_productivity; the file code differs from the config list. Record the code key')
A('matching', 'match_key_code', 'cem_condprop;cem_owngrp;cem_fortyp;cem_ecoregion;cem_stdorg;cem_sitecl;cem_age;cem_ba', 'categorical', '', 'default', C + 'R/02_cem_matching.R', deriv='key_cols in build_cem_key (R/02_cem_matching.R)')
A('matching', 'use_productivity', False, 'boolean', '', 'default', cfg, deriv='CONFIG$cem$use_productivity FALSE; the runner passes no productivity flag')
A('matching', 'iter1_condprop_breaks', '0;0.25;0.5;0.75;1.0', 'vector_summary', '', 'default', cfg, deriv='CONFIG$cem$iter1$condprop_breaks (the code coarsen_condprop is used in apply_coarsening)')
A('matching', 'iter1_stdage_breaks', '0;10;20;30;40;60;80;Inf', 'vector_summary', 'yr', 'default', cfg, deriv='CONFIG$cem$iter1$stdage_breaks')
A('matching', 'iter1_ba_coarsening', 'fine: 20 ft2 ac^-1 increments (coarsen_ba method fine)', 'categorical', 'ft2 ac^-1', 'default', C + 'R/02_cem_matching.R', deriv='apply_coarsening iteration 1 uses coarsen_ba(BA, method = "fine"); config ba_breaks seq(0,300,by=20) is not read in iteration 1', notes='file code over config; config lists the same 20 unit steps')
A('matching', 'iter1_siteclcd_owngrpcd', 'not coarsened', 'categorical', '', 'default', cfg, deriv='iter1 siteclcd_coarsen FALSE, owngrpcd_coarsen FALSE; code uses SITECLCD and OWNGRPCD as is')
A('matching', 'iter2_stdage_breaks', '0;30;80;Inf', 'vector_summary', 'yr', 'default', cfg, deriv='CONFIG$cem$iter2$stdage_breaks')
A('matching', 'iter2_ba_breaks', '0;30;120;Inf', 'vector_summary', 'ft2 ac^-1', 'default', cfg, deriv='CONFIG$cem$iter2$ba_breaks')
A('matching', 'iter2_siteclcd_breaks', '0;2;5;Inf', 'vector_summary', '', 'default', cfg, deriv='CONFIG$cem$iter2$siteclcd_breaks')
A('matching', 'iter2_owngrpcd_map', 'Federal=1,2; State_loc=3; Private=4', 'categorical', '', 'default', cfg, deriv='CONFIG$cem$iter2$owngrpcd_map (code coarsen_owngrp level 2)')
A('matching', 'iter3_stdage_breaks', '0;40;Inf', 'vector_summary', 'yr', 'default', cfg, deriv='CONFIG$cem$iter3$stdage_breaks')
A('matching', 'iter3_ba_breaks', '0;50;Inf', 'vector_summary', 'ft2 ac^-1', 'default', cfg, deriv='CONFIG$cem$iter3$ba_breaks')
A('matching', 'iter3_siteclcd_breaks', '0;3;Inf', 'vector_summary', '', 'default', cfg, deriv='CONFIG$cem$iter3$siteclcd_breaks')
A('matching', 'iter3_owngrp_and_ecoregion', 'ownership dropped (cem_owngrp 1); ecoregion key "0"', 'categorical', '', 'default', C + 'R/02_cem_matching.R', deriv='apply_coarsening iteration 3')
A('matching', 'ecoregion_coarsening_levels', 'level 1 in iteration 1, level 2 in iteration 2, none in iteration 3', 'categorical', '', 'default', C + 'R/02_cem_matching.R', deriv='coarsen_ecoregion(us_l3code or STATECD, level)')
A('cycle', 'cycle_length_yrs', 5, 'integer', 'yr', 'default', cfg, deriv='CONFIG$cycle_length_yrs')
A('cycle', 'moving_window', 3, 'integer', '', 'default', cfg, deriv='CONFIG$moving_window (years for trend estimation per config comment)')
A('cycle', 'baseline_year', 2020, 'integer', 'yr', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='RUNARGS --baseline_year 2020 --baseline_window 5 in run_cem.sh and run_cem_h2pct.sh', notes='the calendar start year of the CEM trajectory beyond the baseline year is not recorded in the files read')
A('cycle', 'baseline_window', 5, 'integer', 'yr', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='RUNARGS')
A('simulation', 'n_simulations_config_default', 100, 'integer', 'simulations', 'default', cfg, deriv='CONFIG$n_simulations in 00_config.R', notes='overridden by --n_sims 20 in all runs; run value is 20')
A('simulation', 'n_sims', 20, 'integer', 'simulations', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='RUNARGS --n_sims 20 (cli override of CONFIG$n_simulations); Simulations: 20 in run logs', notes='README of run_projection says 1000 in the usage example; file value is 20')
A('simulation', 'seed', 'unseeded (CEM_RNG_SEED unset)', 'categorical', '', 'fixed_by_design', S + '/cem/ME/runs/h2pct/RUN_SPEC.txt', deriv='RUN_SPEC.txt seed=unseeded; config seed 42 is not applied by this engine copy: UNVERIFIED')
A('simulation', 'locale', 'C.UTF-8', 'categorical', '', 'fixed_by_design', S + '/cem/ME/runs/h2pct/RUN_SPEC.txt', deriv='LC_ALL and LC_COLLATE pinned in run_cem.sh; RUN_SPEC locale=C.UTF-8')
A('donors', 'untreated_donors', True, 'boolean', '', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='GEN includes --untreated_donors: only non-harvested and non-disturbed remeasured pairs are donors')
A('donors', 'donor_exclusion_pairs_list', 'not used (CEM_EXCLUDE_PAIRS unset)', 'categorical', '', 'fixed_by_design', S + '/cem/ME/runs/h2pct/RUN_SPEC.txt', deriv='RUN_SPEC.txt exclude= (empty) for all runs', notes='MODEL_DOCUMENTATION and the repo page say same location donors are excluded; the runs here show no donor exclusion list and the matching code has no self match filter (grep of R/02 and 06 found none). UNVERIFIED whether same plot donors are excluded elsewhere (for example subject and donor pools built from different periods)')
A('flags', 'common_flags', '--untreated_donors --include_remeasured --use_brms_sdimax --use_disturbance --use_potter_vcc --save_per_plot --skip_supply --skip_report_figs --no_econ --use_owner_stratification --use_owner_balanced', 'categorical', '', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='GEN string in run_cem.sh (also in run_cem_h2pct.sh)')
A('flags', 'maine_extra_flags_scenarios', '--use_decoupled_climate --use_maine_econ --use_v4_prod_mult --v4_prod_mult_strength 1.0', 'categorical', '', 'fixed_by_design', S + '/cem/ME/runs/h2pct/RUN_SPEC.txt', deriv='run_cem_h2pct.sh EXTRA for ME (the --use_county_harvest flag is removed); applies to the Maine no_harvest and h2pct runs', scen='h2pct', notes='the no_harvest run used run_cem.sh unchanged (includes --use_county_harvest for ME); county multiplier mean in the no_harvest log: see per state rows')
A('flags', 'maine_extra_flags_gate', '--use_decoupled_climate --use_maine_econ --use_county_harvest --use_v4_prod_mult --v4_prod_mult_strength 1.0', 'categorical', '', 'fixed_by_design', S + '/repo/engines/cem/run_cem.sh', deriv='EXTRA for ME in run_cem.sh', scen='registered_scoring', notes='gate run, 2 cycles, rcp 4.5; also used for the Maine no_harvest run (run_cem.sh) but harvest rate 0 so county multiplier has no effect')
A('harvest', 'owner_multiplier_landowner_propensity', 'public 0.5; family 1.0; commercial 1.5; other_private 1.2', 'categorical', '', 'default', cfg, deriv='CONFIG$landowner$harvest_propensity (config default; the runs use --use_owner_stratification --use_owner_balanced, whose realized owner multiplier means are logged per state)', notes='UNVERIFIED that these config values enter the runs')
# per state run rows
def grab(txt, pat, g=1, last=False):
    m = re.findall(pat, txt)
    if not m: return None
    return m[-1] if last else m[0]
for st in STATES:
    for run, scen, ncyc in (('gate', 'registered_scoring', 2), ('no_harvest', 'no_harvest', 10), ('h2pct', 'h2pct', 10)):
        D = S + '/cem/%s/runs/%s/' % (st, run)
        lg = open(D + 'runlog_extract.txt').read(); rs = open(D + 'RUN_SPEC.txt').read()
        B = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, ARM, scen, g, p, v, vt, u, status, src, **k)
        ds = grab(lg, r'Donor states: (.*)')
        B('donors', 'donor_states', ds.replace(' ', ''), 'categorical', '', 'fixed_by_design', D + 'runlog_extract.txt', deriv='run_projection.R get_donor_states(%s) printed in run.log' % st, notes='cem_state.sh passes the same donor list to convert_cem.R (DON)')
        uf = re.search(r'Untreated-donor filter: (\d+) -> (\d+) remeasured pairs', lg)
        B('donors', 'untreated_donor_filter_pairs_before_after', '%s -> %s' % uf.groups(), 'categorical', 'remeasured pairs', 'fixed_by_design', D + 'runlog_extract.txt', deriv='aggregate pair counts printed in run.log')
        sd = re.search(r'Subjects: (\d+) \| Donors: (\d+)', lg)
        B('donors', 'n_subjects', int(sd.group(1)), 'integer', 'conditions', 'fixed_by_design', D + 'runlog_extract.txt', deriv='first Subjects line of run.log')
        B('donors', 'n_donors', int(sd.group(2)), 'integer', 'pairs', 'fixed_by_design', D + 'runlog_extract.txt', deriv='first Donors count of run.log')
        B('simulation', 'n_cycles', ncyc, 'integer', 'cycles of 5 yr', 'scenario_setting', D + 'RUN_SPEC.txt', deriv='CYCLES in RUN_SPEC.txt; %d yr horizon' % (5 * ncyc))
        hv = re.search(r'harv=([\d.]+)', rs).group(1)
        B('harvest', 'fixed_harvest_rate_per_cycle', float(hv), 'numeric', 'fraction of area per 5 yr cycle', 'scenario_setting', D + 'RUN_SPEC.txt', deriv='HARV_RATE in RUN_SPEC.txt: 0 means --no_harvest_all; 0.10 per 5 yr cycle = 2.0 percent per yr', notes='gate run rate 0.10 is the registered gate harvest rate' if run == 'gate' else '')
        B('climate', 'climate_rcp', re.search(r'rcp=(\S+)', rs).group(1), 'categorical', '', 'scenario_setting', D + 'RUN_SPEC.txt', deriv='RCP in RUN_SPEC.txt; baseline = no --climate_rcp, multiplier 1')
        fh = re.search(r'county-mult mean=([\d.]+); owner-mult mean=([\d.]+)', lg)
        if fh:
            B('harvest', 'county_multiplier_mean', float(fh.group(1)), 'numeric', '', 'scenario_setting', D + 'runlog_extract.txt', deriv='run.log Fixed harvest line; 1.000 = county multiplier flag off (non Maine states and the Maine h2pct run); Maine gate run has --use_county_harvest', notes=('R12 lookup: ' + grab(lg, r'R12 county-mult lookup loaded: ([^\n]*)')) if grab(lg, r'R12 county-mult lookup loaded: ([^\n]*)') else '')
            B('harvest', 'owner_multiplier_mean', float(fh.group(2)), 'numeric', '', 'scenario_setting', D + 'runlog_extract.txt', deriv='run.log Fixed harvest line (owner stratification and balance)', notes=('R14 lookup: ' + grab(lg, r'R14 owner-mult lookup loaded: ([^\n]*)')) if grab(lg, r'R14 owner-mult lookup loaded: ([^\n]*)') else '')
        if run != 'gate':
            B('flags', 'use_county_harvest', ('--use_county_harvest' in open(D + 'RUN_SPEC.txt').read()) or (st == 'ME' and run == 'no_harvest'), 'boolean', '', 'scenario_setting', D + 'RUN_SPEC.txt', deriv=('Maine h2pct: flag removed in run_cem_h2pct.sh (diff against run_cem.sh line 45); Maine no_harvest: run_cem.sh keeps the flag; other states never carry it (EXTRA only for ME)') if st == 'ME' else 'EXTRA flags only for Maine')
    R(MD, VER, st, ARM, 'ALL', 'engine', 'engine_run_dir_spec', 'cores 14; host %s' % ('c0016' if st in ('ME', 'NH', 'VT') else 'c0015'), 'categorical', '', 'fixed_by_design', S + '/cem/%s/runs/h2pct/RUN_SPEC.txt' % st, deriv='RUN_SPEC.txt first line', notes='compute detail, not a model parameter')
# donor exclusion row for maine quoted doc
NR(MD, VER, 'ALL', ARM, 'ALL', 'harvest', 'harvest_choice_model_coefficients', 'vector_summary', '', C + 'R/03_harvest_choice.R', 'harvest choice coefficient tables (harvest_coefficients.csv per CONFIG coeff_file) are not in the staged config folder listing (config/ has maine_county_harvest_calibration.csv, maine_county_harvest_logit_offset.csv, cem_productivity_multipliers_v4.csv); runs use fixed_harvest_rate so the economic choice model is bypassed for the scenarios: UNVERIFIED')
