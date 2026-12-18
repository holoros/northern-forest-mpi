# Amendment H1: harvest_2pct, a 2.0 percent per year area harvest rule for the Maine engines (filed 18 December 2026, before any result was read)

Amends nothing in `ma_06_scenarios_FROZEN_2026-10-19.yml` (md5 9b48fdeb094332a88810c7b1547835d4) or Amendments 1 to 3 of the scenario set. It adds one scenario, `harvest_2pct`, on the frozen Maine design (3,565 stands, 2025 to 2075, baseline climate). Requested by Aaron Weiskittel on 18 December 2026 ("2% per year harvest everywhere"; scope chosen: Maine engines plus Gompertz in Maine).

Definition. Harvested area equals 2.0 percent of forest area per year. Tree list engines (OSM, AcadianGY 14.1, AcadianGY 14.3): the Amendment 3 schedule machinery (`engines/fvs/fia_matched.py`, regime entry intervals and removal fractions from the frozen file) with the area target set to 0.02 x 6,982,453.64 ha = 139,649.07 ha per year (frame forest area of the T5 OSM solution) and the removal fraction multiplier k_r = 1 (frozen bau removal fractions, no stock calibration). The entry probability multiplier k_a is solved by the existing routine so the design based harvested area at offsets 5 and 10 matches the target. Gompertz CBM-CFS3 (`cbm_af`): harvest events of 2026 on scaled by k_af by secant until the mean annual harvested area over calendar 2026 to 2075 equals 0.02 x 7,090,802.17 ha (the build forest area), tolerance 0.5 percent.

Output naming. The tree engines write the schedule under the id `bau_fia_matched` because the code path is shared; every output folder of this amendment is under `h2pct_20261218/out_<engine>`, so the folder, not the id, identifies the scenario. These rows are reported as `harvest_2pct` and never mixed with the Amendment 3 `bau_fia_matched` rows.

Not applicable. FIA yield curves have no annual area harvest rule, so they carry no `harvest_2pct` row. CEM, FVS and LANDIS for Maine are outside this amendment (LANDIS carries its own 2 percent PartialHarvest scenario, Track B).

Acceptance. Realized harvested area within 0.1 percentage points of 2.0 percent of forest area (tree engines: the window offsets 5 and 10; cbm_af: 2026 to 2075), checked against the scenario metadata of each run.

Runs (Cardinal, account PUOM0008): `h2pct_treelist.sbatch` (job 18075300, array osm, acd141, acd143) and `cbm_af_h2pct.sbatch` (job 18075371). acd141 uses csi 14 m as in the T5 run; acd143 uses the A0 defaults of the `acd143_c1` run. Repository commit b92c437 (no engine or config file differs from the T5 commit 365fdd1).
