from build_common import *
MD = 'LANDIS-II'
VER = 'LANDIS-II v8 7c255eed (engine_meta.json, Maine run); Biomass Succession extension version: engine_meta.json climate note says "Biomass Succession v7"; MODEL_DOCUMENTATION says not recorded'
TG = S + '/landis_tgz/'
LME = S + '/ld_me/'
spp_all, sd_all = [], []
def blocks(path):
    t = open(path).read()
    d = {}
    d['timestep'] = re.search(r'^Timestep\s+(\d+)', t, re.M).group(1)
    d['seeding'] = re.search(r'^SeedingAlgorithm\s+(\w+)', t, re.M).group(1)
    m = re.search(r'MinRelativeBiomass\n(.*?)\nSufficientLight', t, re.S); d['minrel'] = ' | '.join(' '.join(l.split()) for l in m.group(1).strip().split('\n'))
    m = re.search(r'SufficientLight\n(.*?)\nSpeciesDataFile', t, re.S); d['suff'] = ' | '.join(' '.join(l.split()) for l in m.group(1).strip().split('\n'))
    m = re.search(r'EcoregionParameters\n>>.*?\n(.*?)\nSpeciesEcoregionDataFile', t, re.S); d['aet'] = ';'.join('%s:%s' % tuple(l.split()) for l in m.group(1).strip().split('\n'))
    m = re.search(r'FireReductionParameters\n(.*?)\nHarvestReductionParameters', t, re.S); d['fire'] = ' | '.join(' '.join(l.split()) for l in m.group(1).strip().split('\n'))
    m = re.search(r'HarvestReductionParameters\n(.*)$', t, re.S); d['harv'] = ' | '.join(' '.join(l.split()) for l in m.group(1).strip().split('\n') if l.strip())
    return d
def runspec_params(txt):
    d = {}
    for k in ('anpp', 'bmx', 'pe'):
        m = re.search(r'\b%s=([\d.]+)' % k, txt)
        d[k] = m.group(1) if m else None
    m = re.search(r'table=(\S+)', txt); d['table'] = m.group(1) if m else None
    m = re.search(r'md5=(\w+)', txt); d['md5'] = m.group(1) if m else None
    m = re.search(r'ecos=([\d ]+?)(?:\s+rows|\s+duration|$)', txt); d['ecos'] = m.group(1).strip() if m else None
    return d
# per state input tables
for st in STATES:
    D = TG + st + '/'
    spp = pd.read_csv(D + 'SppEcoregionData_fia.csv'); spp.insert(0, 'state', st); spp_all.append(spp)
    spd = pd.read_csv(D + 'SpeciesData.csv')
    stxt = open(D + 'species.txt').read()
    lines = [l.split() for l in stxt.split('\n') if re.match(r'^[A-Z]+\s+\d+', l)]
    sp2 = pd.DataFrame(lines, columns=['SpeciesCode', 'Longevity', 'Maturity', 'SeedDistEffective', 'SeedDistMaximum', 'VegReprodProb', 'SproutAgeMin', 'SproutAgeMax', 'PostFireRegen'])
    mm = spd.merge(sp2, on='SpeciesCode', how='outer'); mm.insert(0, 'state', st); sd_all.append(mm)
    rs = open(D + 'RUN_SPEC.txt').read(); bs = pd.read_csv(D + 'build_summary.csv').iloc[0]
    rp = runspec_params(rs); bl = blocks(D + 'biomass_succession.txt')
    arm = rs.split()[1]
    A = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, st, arm, k.pop('scen', 'ALL'), g, p, v, vt, u, status, src, **k)
    A('engine', 'cell_size', int(bs.cell_m), 'integer', 'm', 'fixed_by_design', D + 'build_summary.csv', deriv='build_summary.csv cell_m (CellLength 270 in scenario.txt)')
    A('engine', 'timestep', int(bl['timestep']), 'integer', 'yr', 'fixed_by_design', D + 'biomass_succession.txt', deriv='Timestep in biomass_succession.txt')
    A('engine', 'seeding_algorithm', bl['seeding'], 'categorical', '', 'default', D + 'biomass_succession.txt', deriv='SeedingAlgorithm')
    A('engine', 'active_cells', int(bs.active_cells), 'integer', 'cells', 'fixed_by_design', D + 'build_summary.csv', deriv='build_summary.csv', notes='eco_cells_270 %s; active share of ecoregion cells %s; active area %s ha' % (bs.eco_cells_270, bs.active_share_of_eco, bs.active_ha))
    A('engine', 'ic_implied_year0_biomass', float(bs.ic_implied_year0_Tg), 'numeric', 'Tg', 'calibrated', D + 'build_summary.csv', deriv='initial community biomass implied at year 0 (TreeMap based initial communities; see ME anchor in the ME build)', notes='unit label Tg as in build_summary column; dry biomass assumed: UNVERIFIED')
    A('succession', 'min_relative_biomass', bl['minrel'], 'vector_summary', '', 'default', D + 'biomass_succession.txt', deriv='MinRelativeBiomass block (shade classes 1 to 5 by ecoregion)')
    A('succession', 'sufficient_light', bl['suff'], 'vector_summary', '', 'default', D + 'biomass_succession.txt', deriv='SufficientLight block')
    A('succession', 'aet_by_ecoregion', bl['aet'], 'vector_summary', 'mm', 'default', D + 'biomass_succession.txt', deriv='EcoregionParameters AET (ecoregion:mm)')
    A('succession', 'fire_reduction_parameters', bl['fire'], 'vector_summary', '', 'default', D + 'biomass_succession.txt', deriv='FireReductionParameters')
    A('succession', 'harvest_reduction_parameters', bl['harv'], 'vector_summary', '', 'default', D + 'biomass_succession.txt', deriv='HarvestReductionParameters (name, reduction fractions)')
    A('climate', 'climate_config', 'Monthly_AverageAllYears from climate.csv; spin up the same; no fire climate', 'categorical', '', 'fixed_by_design', D + 'climate-generator.txt', deriv='climate-generator.txt; no climate change drivers (MODEL_DOCUMENTATION: no climate tables)')
    A('fit', 'anpp_multiplier', float(rp['anpp']) if rp['anpp'] else '', 'numeric', '', 'calibrated', D + 'RUN_SPEC.txt', fitdata='FIA net growth per state (run name fit_..._d10_confirm; objective and search not found)', deriv='anpp= in RUN_SPEC.txt applied to the SppEcoregionData ANPPmax', notes=('ME: the multipliers 2.5 and 3 are baked into the run table (table = SppEcoregionData_fia x 2.5 on ANPPmax and x 3 on BiomassMax, verified against the unscaled Cardinal ME file); RUN_SPEC shows anpp=1 bmx=1' if st == 'ME' else 'whether the multiplier is already in the staged table or applied at build is not stated in RUN_SPEC: UNVERIFIED'))
    A('fit', 'biomass_max_multiplier', float(rp['bmx']) if rp['bmx'] else '', 'numeric', '', 'calibrated', D + 'RUN_SPEC.txt', fitdata='FIA net growth per state', deriv='bmx= in RUN_SPEC.txt applied to BiomassMax')
    if rp['pe']: A('fit', 'prob_establish_override', float(rp['pe']), 'numeric', '', 'calibrated', D + 'RUN_SPEC.txt', fitdata='FIA net growth per state', deriv='pe= in RUN_SPEC.txt', notes='meaning (value that replaces or scales ProbEstablish) is not defined in the files read: UNVERIFIED')
    A('fit', 'sppecoregion_table', rp['table'], 'file', '', 'calibrated', D + 'RUN_SPEC.txt', deriv='table= in RUN_SPEC.txt', notes='md5 %s as stated in RUN_SPEC (first 8 hex); the staged table md5 is in source of the detail rows' % rp['md5'] if rp['md5'] else 'filtered to run ecoregions')
    NR(MD, VER, st, arm, 'ALL', 'fit', 'fit_rule_to_fia_net_growth', 'categorical', '', D + 'RUN_SPEC.txt', 'MODEL_DOCUMENTATION says species by ecoregion tables are fitted per state to FIA plots and FIA net growth; the objective, loss and search grid are not in the files read (only run names d10_confirm and multipliers); Cardinal landis2 scripts not located')
    sp_s = spp[spp.Year == spp.Year.min()]
    A('sppecoregion', 'sppecoregion_table_summary', '%d rows; %d species; ecoregions %s; ANPPmax %s to %s; BiomassMax %s to %s' % (len(spp), spp.SpeciesCode.nunique(), ';'.join(map(str, sorted(spp.EcoregionName.unique()))), spp.ANPPmax.min(), spp.ANPPmax.max(), spp.BiomassMax.min(), spp.BiomassMax.max()), 'vector_summary', 'g m^-2 (ANPPmax per yr; BiomassMax)', 'calibrated', D + 'SppEcoregionData_fia.csv', fitdata='FIA plots and net growth (partly in sample, per docs)', deriv='Year,EcoregionName,SpeciesCode,ProbEstablish,ProbMortality,ANPPmax,BiomassMax', detail='detail_landis_sppecoregion.csv', notes='units are LANDIS Biomass Succession standard (g m^-2); not stated in the files: UNVERIFIED')
    A('species', 'species_data_summary', '%d species; columns LeafLongevity, WoodDecayRate, MortalityCurve, GrowthCurve, LeafLignin, ShadeTolerance, FireTolerance plus longevity, maturity, seed dispersal, sprouting, post fire regeneration' % len(mm), 'vector_summary', '', 'default', D + 'SpeciesData.csv', deriv='SpeciesData.csv and species.txt (NH species.txt header: copied from the NE template of the Maine inputs, generated 2026-09-29)', detail='detail_landis_species_data.csv')
# Maine scenarios
for run, scen in (('no_harvest', 'no_harvest'), ('h2pct', 'h2pct')):
    D = LME + 'scenarios/runs/%s/' % run
    rs = open(D + 'RUN_SPEC.txt').read(); sc_ = open(D + 'scenario.txt').read()
    arm = 'registered_tables'
    B = lambda g, p, v, vt, u, status, src, **k: R(MD, VER, 'ME', arm, scen, g, p, v, vt, u, status, src, **k)
    dur = int(re.search(r'Duration\s+(\d+)', sc_).group(1)); seed = int(re.search(r'RandomNumberSeed\s+(\d+)', sc_).group(1))
    B('scenario_setting', 'duration', dur, 'integer', 'yr', 'scenario_setting', D + 'scenario.txt', deriv='Duration in scenario.txt')
    B('scenario_setting', 'random_seed', seed, 'integer', '', 'scenario_setting', D + 'scenario.txt', deriv='RandomNumberSeed')
    B('scenario_setting', 'cell_length', 270, 'integer', 'm', 'fixed_by_design', D + 'scenario.txt', deriv='CellLength')
    B('scenario_setting', 'run_spec', rs.strip(), 'categorical', '', 'scenario_setting', D + 'RUN_SPEC.txt', deriv='RUN_SPEC.txt; table md5 prefix b7336118 equals the staged ME table')
    NR(MD, VER, 'ME', arm, scen, 'scenario_setting', 'start_year_calendar', 'integer', 'yr', D + 'scenario.txt', 'trajectory.csv year is years since start (0 to 50); no calendar year in the scenario files. Initial communities come from TreeMap 2022 anchored to the Maine FIA 2024 target stock (anchor_scale in build calibration.json)')
    if run == 'h2pct':
        t = open(D + 'biomass-harvest.txt').read()
        B('harvest', 'harvest_extension', 'Biomass Harvest', 'categorical', '', 'scenario_setting', D + 'scenario.txt', deriv='scenario.txt lists "Biomass Harvest" biomass-harvest.txt')
        B('harvest', 'harvest_timestep', int(re.search(r'Timestep\s+(\d+)', t).group(1)), 'integer', 'yr', 'scenario_setting', D + 'biomass-harvest.txt', deriv='Timestep')
        B('harvest', 'prescription', 'PartialHarvest: StandRanking Random, MinimumAge 5, SiteSelection Complete', 'categorical', '', 'scenario_setting', D + 'biomass-harvest.txt', deriv='Prescription block')
        B('harvest', 'cohorts_removed', 'species list of 15, ages 1-400, 50 percent of each cohort biomass (BF SM BE RS WS BS CE YB RM IH PINE ASH HE RO HICK)', 'categorical', '', 'scenario_setting', D + 'biomass-harvest.txt', deriv='CohortsRemoved SpeciesList 1-400(50%)')
        B('harvest', 'harvest_area_per_step', 0.10, 'numeric', 'fraction of management area per 5 yr step', 'scenario_setting', D + 'biomass-harvest.txt', deriv='HarvestImplementations MgmtArea 1 PartialHarvest 10%; run_spec harvest_pct=10; equals 2.0 percent per yr (landis_harvest_area_rate 0.10 in h2pct_scenarios yml)', notes='the frozen bau is 2.2 percent per step per scenario yml note; h2pct rate is the Track B rule')
        B('harvest', 'harvest_reduction_parameters', 'PerseusBA50 0.5 0.15 0.5 0.0; PartialHarvest 0.5 0.15 0.5 0.0', 'categorical', '', 'scenario_setting', D + 'biomass_succession.txt', deriv='HarvestReductionParameters (PartialHarvest added for h2pct)')
        B('harvest', 'management_area_map', 'management-area.tif single area (MgmtArea 1); stands.tif', 'categorical', '', 'scenario_setting', D + 'biomass-harvest.txt', deriv='ManagementAreas and Stands in biomass-harvest.txt; map files not read')
    else:
        B('harvest', 'harvest_extension', 'none', 'categorical', '', 'scenario_setting', D + 'scenario.txt', deriv='scenario.txt has no harvest extension; natural fire and wind not modelled (no disturbance extension listed)')
# ME build calibration
cal = json.load(open(LME + 'build/calibration.json'))
for k, u in (('anchor_scale', ''), ('anchor_target_tg', 'Tg dry biomass'), ('raw_in_aoi_tg', 'Tg')):
    R(MD, VER, 'ME', 'registered_tables', 'ALL', 'calibration', 'initial_community_' + k, cal[k], 'numeric', u, 'calibrated', LME + 'build/calibration.json', fitdata='FIA 2024 stock target (Maine)', deriv='build_ic_v3_drybio_s43.R scales TreeMap initial communities so AOI biomass matches the target (anchor: in AOI raw 557.017 Tg, target 762.430 Tg, scale 1.36877)')
em = json.load(open(LME + 'engine_meta.json'))
R(MD, VER, 'ME', 'registered_tables', 'ALL', 'engine', 'cell_size_engine_meta', em['cell_m'], 'numeric', 'm', 'fixed_by_design', LME + 'engine_meta.json', deriv='cell_m')
R(MD, VER, 'ME', 'registered_tables', 'ALL', 'engine', 'biomass_succession_extension_version', '7', 'categorical', '', 'default', LME + 'engine_meta.json', deriv='climate field text: "Biomass Succession v7 reads no climate in this configuration (s43 climtest)"', notes='MODEL_DOCUMENTATION says the version is not recorded and the verify report notes NOT_FOUND; engine_meta.json carries v7. File value recorded')
for st in ('NH', 'VT', 'MI', 'WI', 'MN'):
    NR(MD, VER, st, 'ALL', 'h2pct', 'scenario_setting', 'scenario_runs', 'categorical', '', S + '/trackB_scenario_summary.csv', 'no LANDIS-II no_harvest or h2pct scenario run exists for %s (scenarios Maine only per MODEL_DOCUMENTATION and trkD README)' % st)
write_detail('detail_landis_sppecoregion.csv', pd.concat(spp_all))
write_detail('detail_landis_species_data.csv', pd.concat(sd_all))
