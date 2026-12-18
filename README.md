# northern-forest-mpi

Replication code and state-level results for the Northern Forest multi-model evaluation: eight forest carbon projection models and an equal-weight ensemble scored against US Forest Service FIA remeasurements in Maine, New Hampshire, Vermont, Michigan, Wisconsin and Minnesota with a composite Model Performance Index (MPI, 0 to 100).

The manuscript is in preparation (target: Forest Ecology and Management). The general area-of-interest workflow that runs the engines lives in a separate repository, [holoros/multimodel-carbon](https://github.com/holoros/multimodel-carbon); this repository holds only the code behind the paper's scores, figures and tables.

## Start here

You do not need to use Git to read this repository. Every link below opens in the browser. The technical report was circulated by email on 10 December 2026; this repository holds the code and aggregate tables behind it.

| If you want | Open |
|:-|:-|
| What each model is, its data, assumptions and known gaps | [docs/MODEL_DOCUMENTATION.md](docs/MODEL_DOCUMENTATION.md) |
| Every parameter of every model, with its source file and status | [tracks/trkN_parameter_registry/registry](tracks/trkN_parameter_registry/registry) (`parameter_registry.csv`, `SCHEMA.md`) |
| The no harvest and 2.0% per year scenario results | [tracks/trkD_scenarios](tracks/trkD_scenarios) and [tracks/trkM_all_model_trajectories](tracks/trkM_all_model_trajectories) |
| Maine 2.0% per year harvest for OSM, AcadianGY 14.1 and 14.3 and Gompertz CBM-CFS3, and the capped LANDIS runs for six states (18 December 2026) | [tracks/h2pct_20261218](tracks/h2pct_20261218) |
| The four report figures | [tracks/trkK_techreport_figures](tracks/trkK_techreport_figures) |
| The model performance scorecard and scoring code | [scoring](scoring) and [data](data) |
| How to run a no harvest scenario in your own model | Section 4 of [docs/MODEL_DOCUMENTATION.md](docs/MODEL_DOCUMENTATION.md) |

## Status of claims

The manuscript is in preparation and has not been submitted. The technical report is a draft. Numbers are meant to trace to aggregate files here or to the parameter registry; items that could not be traced are marked "not recorded" or "unverified" in the documentation rather than filled in. The related repository [holoros/landis2HPC](https://github.com/holoros/landis2HPC) contains unreviewed planning and draft text generated with AI assistance; its `docs/STATUS.md` says which statements there are not reliable. Text in neither repository has been submitted to a journal.

## Contents

| Folder | What it holds |
|:-|:-|
| `scoring/` | The MPI scorer: pillars P1 to P5 (statewide totals and uncut pairs, hindcast, Bakuzis realism, cut pairs, FIA trend), bootstrap intervals (1,000 draws, seed 20261103), the second-path R check (`second_path_mpi.R`) and unit tests (`test_rc.py`) |
| `datapack/` | Builders for the manuscript data pack: scorecard (Fig. 1), growth component ratios on uncut and cut pairs (Fig. 2), TreeMap versus FIA initialization contrasts (Fig. 3), Table 1 and Table 2; `run_queue3.sh` gives the run order |
| `tracks/trkA_harvest/` | Harvest choice layer (refit of Zhao, Daigneault and Weiskittel 2020 with county-blocked folds) and the linked IMF2 framework |
| `tracks/trkB_engine_fixes/` | FVS-NE in-engine density-dependent mortality and the CEM removals split |
| `tracks/trkC_ga_in/` | Georgia and Indiana extension: FVS SN and CS curve tables for CBM-CFS3 with FVS curves (code key `cbm_gated`, whole-plot basis), CEM cut-pair port, LANDIS-II Georgia |
| `prereg/` | Pre-registrations (frozen by md5 before scoring), the Track C amendment and the logged deviations |
| `tracks/trkD_scenarios/` to `tracks/trkM_all_model_trajectories/` | Scenario runs (no harvest and 2.0% per year), Garcia stand model and mapping tests, New York extension, CBM clearcut rerun, FIA yield curve no harvest rerun, land value join, AcadianGY 14.3 leave one out, report figures and all model trajectories; each has its own README |
| `tracks/h2pct_20261218/` | Amendment H1 (`harvest_2pct`, 2.0% of forest area per year) on the frozen Maine design for OSM, AcadianGY 14.1 and 14.3 and Gompertz CBM-CFS3; capped LANDIS for NH, VT, MI, WI, MN and ME; run scripts and aggregate results; see its README |
| `tracks/trkN_parameter_registry/` | Parameter registry (1,604 rows) and the inverse parameterization framework (tested on a surrogate adapter only) |
| `docs/` | Model documentation and the scenario track notes |
| `data/` | State-level outputs used for the figures and tables (no plot-level records) |
| `figures/` | Scripts that draw Figures 1 to 3 from `data/` (the technical report has four figures; see `tracks/trkK_techreport_figures`) |

## Model names in the code and in the paper

The scripts, pre-registrations and logs use short internal keys. The paper uses descriptive names.

| Code key or term | Name in the paper | What it is |
|:-|:-|:-|
| `fvs` | FVS default | Forest Vegetation Simulator, Northeast (ME, NH, VT) or Lake States (MI, WI, MN) variant, no calibration |
| `osm` | OSM | Open Stand Model 2.26.1, Acadian variant (Maine only) |
| `acd141` | AcadianGY 14.1 | Acadian individual-tree model with refit increment equations (Kuehne et al. 2022; Maine only) |
| `cem` | CEM | Plot imputation by coarsened exact matching to remeasured FIA donor plots |
| `landis` | LANDIS-II | LANDIS-II v8 with Biomass Succession |
| `cbm_gated` ("CBM gated") | CBM-CFS3 with FVS curves | CBM-CFS3 (libcbm 2.10.2) driven by Chapman-Richards volume curves fitted to calibrated FVS projections of FIA conditions (FVS_FIAW_NEW cell of the registered gate plan; Georgia and Indiana used curves from default FVS) |
| `cbm_af` ("CBM AF", "American Forests method") | CBM-CFS3 with Gompertz curves | CBM-CFS3 driven by Gompertz volume curves fitted to FIA plots by forest type group and productivity class, following Papa et al. (2023); presets for ME, MI, WI and MN only |
| `fia_curves` | FIA yield curves | Empirical biomass yield curves fitted to the same FIA plots (in sample, net growth only) |
| `E_state` ("state ensemble") | Ensemble | Equal-weight mean of the members available in each state |
| tier 1 / tier 2 | fully scored / partially scored | Coverage of the pillar weight at least 0.65 / below 0.65 |
| mirror (AF mirror) | reconstruction | Reconstruction of Lake States CBM-CFS3 configurations after the American Forests method of Papa et al. (2023), which covers Maryland and Pennsylvania; no Lake States publication by Papa et al. was found |

## Model versions and sources

One row per model. Hashes are md5 unless a commit is named. Repositories marked private cannot be opened without being added as a collaborator.

| Model | Version, commit or md5 | Source | Recorded in |
|:-|:-|:-|:-|
| FVS default | fvs-modern commit `895f5aa03ba7d07aed326eb2e6ea6a2331f0936c`, build `bin-v1_20260906`; `FVSne` `d764e6776d57d0e626cd2d447c4dad70`, `FVSls` `7a4883c13ba1dd99547215c83ec1d647` | [advanced-forestry-systems/fvs-modern](https://github.com/advanced-forestry-systems/fvs-modern) (public; mirror at [holoros/fvs-modern](https://github.com/holoros/fvs-modern), public) | `engine_meta.json` of each run (server only); `config/fvs/arms.yaml` and `profiles/cardinal/host.yaml` in multimodel-carbon at `7d5c9fa8d818` (feature branch `feat/perseus-me-mpi22` of the private repository, not its `main`) |
| OSM | 2.26.1 Acadian variant (banner 2.26.0); `OSM.ConsoleApp` `6ae5235b50019dd80fa253ed284b27c9` | FORUS Research, per the install instructions shipped with the binary: https://forusresearch.com/downloads/osm/help/OSM.HelpFiles/OSM.Install.htm (not a repository) | `engine_meta.json` (osm) and the binary itself, md5 rechecked 4 Dec 2026 |
| AcadianGY 14.1 | [holoros/fvs-acd](https://github.com/holoros/fvs-acd) (public) tag `research-14.1` (same blob, md5 verified; `main` has moved on and `engine/AcadianGY_14.1.r` is not on `main`); the run used commit `14aceaec5a27` (PR 18); `engine/AcadianGY_14.1.r` `0bf27dde81240e6bdf59c9a90f0051bd` | https://github.com/holoros/fvs-acd | `engine_meta.json` (acd141); blob md5 rechecked on GitHub at that commit and at the tag, 5 Dec 2026 |
| AcadianGY 14.3 (production 12.5.1 plus the 14.3 switches; a separate scorecard row, not one of the eight scored models) | branch `production/14.3-f53216b`, head `15ae8256cde5`; `production/AcadianGY.R` `b137017bd29697712dff17a5423e9026` | https://github.com/holoros/fvs-acd (public) | blob md5 rechecked on GitHub at that head |
| CEM | `engine_seeded_v2`, seed 20261029 (recorded in `engine_meta.json`, local; the code reads the environment variable `CEM_RNG_SEED`), multimodel-carbon commit `3337f39d4dc1` (on feature branches of the private repository, not on its `main`); study engine copied from `engine_fix2` (`run_projection.R` upstream md5 `976d836b63d4241be840b422a14b26ac`; upstream source unverified, no `run_projection.R` version on `main` of fia-cem-maine has that md5); fia-cem-maine commit unverified | [holoros/fia-cem-maine](https://github.com/holoros/fia-cem-maine) (public); framework copy in holoros/multimodel-carbon (private) | `engine_meta.json` (cem); `engines/cem/engine_seeded/UPSTREAM_MD5.txt` |
| LANDIS-II | v8 image `landis-ii_v8_allext_v1.0.sif` `7c255eedb76f248e4386f184e2d70dbe`, Biomass Succession v7, Biomass Harvest v6; landis2HPC commit unverified | [holoros/landis2HPC](https://github.com/holoros/landis2HPC) (public) | `engine_meta.json` (landis); `engines/landis/engine.yaml` and `docs/PERSEUS_ME_V23_B_PREREG.md` in multimodel-carbon (private); `docs/PERSEUS_ME_V23_B_PREREG.md` exists only on branch `feat/perseus-me-v23-trackB`, not on `main` |
| CBM-CFS3 with FVS curves | libcbm 2.10.2 ([cat-cfs/libcbm_py](https://github.com/cat-cfs/libcbm_py), public, tag 2.10.2); AIDB `cbm_defaults_<state>.db` version and md5 unverified; Chapman-Richards curves from `tracks/trkC_ga_in/build_sit_yield_from_fvs_DRAFT_2026-09-17.R` in this repository | https://github.com/cat-cfs/libcbm_py | `engine_meta.json` (cbm_gated); `prereg/trkC_ga_in_PREREG.md` |
| CBM-CFS3 with Gompertz curves | `cbm_af` multimodel-carbon commit `9bf19986c048` (on feature branches of the private repository, not on its `main`); Gompertz curves in `engines/cbm_af/cbm_af/curves.py`; method of Papa et al. (2023); AIDB unverified | holoros/multimodel-carbon (private) | `engine_meta.json` (cbm_af); `engines/cbm_af/METHODS.md` |
| FIA yield curves | port of `ycx_canonical_ci_fiadb.R` as `engines/fia_curves/yc_project.R` in multimodel-carbon at `7d5c9fa8d818` (feature branch `feat/perseus-me-mpi22` of the private repository, not its `main`); curve table `yc_gate.csv` `4816c641e05bd80063ce9f1c9041a76e`; commit of the original ycx script unverified (candidate only: `d1eed0daa3bc` in [holoros/perseus-forest-intelligence](https://github.com/holoros/perseus-forest-intelligence), "Add canonical CONUS YC producers + inputs for provenance (#87)", not proven to be the ported version) | holoros/multimodel-carbon (private) | `engine_meta.json` (fia_curves) |
| García 2011 loblolly (not one of the eight scored models) | multimodel-carbon branch `feat/loblolly-garcia-20261203`, commit `9f9e10cf9cfd2bb0e3eb38481193a38abbc4a999` | holoros/multimodel-carbon (private) | `tracks/loblolly_garcia/PREREG_garcia_lob.md` on that branch |

This repository and the engine repositories above are public, but [holoros/multimodel-carbon](https://github.com/holoros/multimodel-carbon), which holds the engine adapters, the CBM-CFS3 and FIA curve code and the loblolly branch, is private until submission; to be added as a collaborator, ask Aaron Weiskittel. The `engine_meta.json` files sit with the plot-level outputs on the original server, so the hashes and commits above are the public record of them. Track B used a firebreather rebuild of fvs-modern `9c99ff1` (`FVSne` `ba9d0fa463c3bcc8d2e7e57d84310965`), recorded in `prereg/trkB_engine_fixes_PREREG.md`. The pre-registrations, deviations and the sensitivity plan are in `prereg/` and `tracks/sens_20261115/PREREG.md`. Where a cell says unverified, no record of that value was found.

## Reproduce the figures

```bash
pip install pandas numpy matplotlib
python figures/make_fig1_fig3.py data/fig1_scorecard_v3.csv figures/out
python figures/make_fig2.py data/fig2_components.csv figures/out
```

`data/fig1_scorecard_v3.csv` is the manuscript scorecard: `v2` plus the Maine LANDIS-II cut-plot score and the Maine ensemble rescored with it. Figure 3 values are transcribed in `make_fig1_fig3.py` from `data/fig3_treemap_direct.csv` and `data/fig3_treemap_phase2.csv`.

## Rerun the scoring

The scoring and track scripts were run on a single Linux server (Python 3.9, R 4.x with data.table) and still carry that server's absolute paths (`~/perseus_me/...`); set them to your own layout before running. Engine runs (FVS, OSM, AcadianGY, CEM, LANDIS-II, CBM-CFS3 through libcbm) come from multimodel-carbon and the engine repositories it names.

## What is not here

- FIA plot coordinates. Public FIA coordinates are perturbed; some steps (CEM matching covariates and raster extractions) used true plot locations under a US Forest Service data agreement. Those inputs and every plot-level intermediate stay on the original server. Rerunning those steps with public coordinates is possible but will not reproduce the scores exactly.
- Plot-level model outputs, engine binaries and large intermediate files.

## License and citation

Code is released under the MIT License. Please cite the manuscript once published; until then cite this repository using `CITATION.cff`.

## Funding

NCASI Model Evaluation Phase II and the USDA NIFA PERSEUS project.
