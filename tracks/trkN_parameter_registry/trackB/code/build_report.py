import pandas as pd, json, os
T = '/home/aaron/jobs/param_registry_20261211/trackB'
df = pd.read_csv(T + '/rows_trackB.csv', dtype=str).fillna('')
inv = json.load(open(T + '/inventory.json'))
L = []
L.append('# Track B parameter registry report (extracted 2026-12-11)\n')
L.append('Output: `rows_trackB.csv` (%d rows, schema columns in SCHEMA.md order), detail CSVs `detail_*.csv`, staged read-only copies of source files under `_src/` (aggregate files only; no plot coordinates, plot ids or per plot records), `inventory.json`, builders `build_*.py`.\n' % len(df))
L.append('## Rows per model and state\n')
L.append(df.groupby(['model', 'state']).size().unstack(fill_value=0).to_markdown() + '\n')
L.append('Rows by status\n')
L.append(df.status.value_counts().to_frame('rows').to_markdown() + '\n')
L.append('## Detail files\n')
for f in sorted(x for x in os.listdir(T) if x.startswith('detail_')):
    d = pd.read_csv(T + '/' + f); L.append('- `%s`: %d rows, columns %s' % (f, len(d), ', '.join(d.columns[:10]) + (' ...' if len(d.columns) > 10 else '')))
L.append('\n## Not found (status not_recorded rows)\n')
nr = df[df.status == 'not_recorded'][['model', 'state', 'parameter', 'notes']]
g = nr.groupby(['model', 'parameter']).agg(states=('state', lambda x: ','.join(x)), notes=('notes', 'first')).reset_index()
for _, r in g.iterrows(): L.append('- %s | %s | states %s: %s' % (r.model, r.parameter, r.states, r.notes))
L.append('\n## Disagreements between prose and files (file value recorded)\n')
L += ['- CBM Gompertz: MODEL_DOCUMENTATION and trackA_facts list presets ME, MI, WI, MN; engine.yaml and presets/ hold WI, MN, MI, MD, PA, and Cardinal has no cbm_af_ME run. No ME row was produced.',
      '- CBM Gompertz horizon: MODEL_DOCUMENTATION says 2006 to 2100; run_meta.json and METHODS.md say start_year 2007, 94 annual steps to 2100.',
      '- LANDIS-II: MODEL_DOCUMENTATION says the Biomass Succession version is not recorded; engine_meta.json (ME) says "Biomass Succession v7". File value recorded as 7 with this note. LANDIS-II v8 build id 7c255eed is from engine_meta.json (Maine only).',
      '- CEM: documentation says same location donors are excluded; run specs show no exclusion list (CEM_EXCLUDE_PAIRS unset) and no self match filter was found in the matching code read.',
      '- CEM: 00_config.R lists match_vars without ecoregion, but build_cem_key in 02_cem_matching.R includes cem_ecoregion; n_simulations is 100 in the config and 20 in every run (--n_sims 20); config seed 42, run unseeded.',
      '- CEM state constants: the file state_constants.csv has rows for ME, MN, WA and GA only; NH, VT, MI and WI take the hardcoded Maine fallback (consistent with the repo page). Fallback is derived from code, no warning in the filtered logs.',
      '- CBM with FVS curves: Chapman-Richards coefficients were not found anywhere; only tabulated volumes (age 0 to 200, 10 yr) per stratum exist in the SITs and bundles.',
      '- FIA curves: addendum says 2025 starts are 68 to 79 percent of the 2024 FIA stock; derived ratios are in rows start_share_of_2024_stock_* (biomass based and carbon based).']
sb = df[df.parameter == 'start_share_of_2024_stock_biomass'][['state', 'value']].set_index('state').value.astype(float)
sc = df[df.parameter == 'start_share_of_2024_stock_carbon'][['state', 'value']].set_index('state').value.astype(float)
L.append('\nDerived start shares (biomass, carbon): ' + '; '.join('%s %.3f, %.3f' % (s, sb[s], sc[s]) for s in sb.index) + '\n')
L.append('## Excluded or absent runs\n')
L += ['- CBM with FVS curves, 2.0 percent per year: Maine and Minnesota (original run) excluded because the harvest did not apply (19.7 and 21.6 TgC removed); rerun with clearcut only (arm FVS_FIAW_NEW_clearcut_rerun).',
      '- CBM with Gompertz curves: MI, MN, WI only; no_harvest runs record 21 to 35 TgC cumulative removals (unexplained per addendum).',
      '- FIA yield curves: no_harvest only; h2pct not applicable (no annual area rule).',
      '- LANDIS-II: scenarios (no_harvest, h2pct) for Maine only; other states have fit run inputs only.',
      '- CEM: runs gate (2 cycles, rate 0.10, RCP 4.5), no_harvest (10 cycles) and h2pct (10 cycles, rate 0.10 per cycle = 2.0 percent per yr, Maine county flag removed) in all six states.\n']
L.append('## Content inventory (source files read, with md5)\n')
L.append('md5 of Cardinal files is of the staged copy; all 162 regular Cardinal copies were re-checked against the originals by ssh md5sum on 2026-12-11 with 0 mismatches. run.log entries carry the md5 of run.log recorded in the extract. AIDB md5 by ssh md5sum.\n')
L.append('| source file | host | md5 |\n|---|---|---|')
for o, v in sorted(inv.items()): L.append('| %s | %s | %s |' % (o, v['host'], v['md5']))
L.append('\nOther files read without rows citing them: SCHEMA.md; stage6/docs/MODEL_DOCUMENTATION.md, scenario-tracks addenda 1 and 2, trkD, trkG, trkH READMEs, repodocs northern-forest-evaluation.md pages, tech_report_20261208 trackA_facts.md and verify_report.md, GitHub northern-forest-mpi b_fit.py and c_fit_sit.R (public repo, via API), multimodel-carbon README (Cardinal copy), cbm_af METHODS.md.')
open(T + '/REPORT.md', 'w').write('\n'.join(L) + '\n')
print(len(L))
