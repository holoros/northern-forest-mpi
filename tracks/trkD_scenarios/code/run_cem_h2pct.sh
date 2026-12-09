#!/bin/bash
# CEM engine runner. Copies the engine (R/, run_projection.R; config/ and data/ as read only symlinks) into
# the run folder, optionally applies the AOI subject filter and donor exclusion patches, and runs one projection.
# Env (all required unless noted):
#   ENGINE_SRC  engine folder (framework: engines/cem/engine_seeded; study: ncasi_gates_20261015/s41/cem/engine_fix2)
#   ENGINE_CONFIG, ENGINE_DATA  optional; config and data folders (default $ENGINE_SRC/config and $ENGINE_SRC/data)
#   CEM_RNG_SEED  optional; engine_seeded calls set.seed with it before the Monte Carlo loop (unset = unseeded)
#   CEM_EXCLUDE_PAIRS  optional; CSV of donor pairs (T1_PLT_CN, T2_PLT_CN[, CONDID]) removed from the donor pool
#   RUN         run folder (created; must not exist)
#   ST          two letter state of the subject plots
#   TAG         run tag (archive folder <ST>_<date>_<TAG>)
#   COUNTIES    optional, comma separated 5 digit FIPS; subjects restricted to these counties
#   MODE        gate | scenario
#   HARV_RATE   fixed harvest rate (study gate 0.10); 0 = --no_harvest_all
#   RCP         4.5 | 8.5 | empty (baseline climate of the frozen set: no --climate_rcp, climate multiplier 1)
#   CYCLES      2 for the gate, 10 for 50 yr scenarios
#   FIA_DATA_DIR, R_LIBS as in the study drivers; CPUS (default SLURM_CPUS_PER_TASK)
set -uo pipefail
# locale pinned (engine_seeded_v2): R's sort() and string collation follow LC_COLLATE
export LC_ALL=C.UTF-8 LC_COLLATE=C.UTF-8
[ -e "$RUN" ] && { echo "ABORT $RUN exists"; exit 1; }
ADAPTER_DIR=${ADAPTER_DIR:-$(cd "$(dirname "$0")" && pwd)}
ENGINE_SRC=$(readlink -f "$ENGINE_SRC")
mkdir -p "$RUN"; cd "$RUN"
cp -r "$ENGINE_SRC/R" "$ENGINE_SRC/run_projection.R" .
[ -e "$ENGINE_SRC/.here" ] && cp "$ENGINE_SRC/.here" .
ln -s "$(readlink -f "${ENGINE_CONFIG:-$ENGINE_SRC/config}")" config; ln -s "$(readlink -f "${ENGINE_DATA:-$ENGINE_SRC/data}")" data
ANCHOR="^  data_list <- prepare_fia_data(CONFIG)$"
patch() { grep -c "$ANCHOR" run_projection.R | grep -qx 1 || { echo "ABORT patch anchor not unique"; exit 2; }
          sed -i "/$ANCHOR/r $ADAPTER_DIR/patches/$1" run_projection.R; }
if [ -n "${COUNTIES:-}" ]; then patch aoi_subject_filter.R; export CEM_AOI_COUNTIES="$COUNTIES"; fi
if [ -n "${CEM_EXCLUDE_PAIRS:-}" ]; then
  [ -s "$CEM_EXCLUDE_PAIRS" ] || { echo "ABORT CEM_EXCLUDE_PAIRS $CEM_EXCLUDE_PAIRS missing or empty"; exit 3; }
  patch donor_exclusion.R; export CEM_EXCLUDE_PAIRS
fi
md5sum R/*.R run_projection.R > ENGINE_MD5.txt
# an engine without the explicit module list sources R/ by sort(); with _PREV_ modules present its code depends on the locale
if ls R/*_PREV_*.R > /dev/null 2>&1 && ! grep -q "mmframe engine_seeded_v2 module list" run_projection.R; then
  echo "WARNING module order by sort() under LC_COLLATE=$LC_COLLATE with _PREV_ modules present: which definitions win depends on the collation" | tee -a RUN_SPEC.txt
fi
GEN="--untreated_donors ${RCP:+--climate_rcp $RCP} --include_remeasured --use_brms_sdimax --use_disturbance --use_potter_vcc \
 --save_per_plot --skip_supply --skip_report_figs --no_econ --use_owner_stratification --use_owner_balanced"
if awk "BEGIN{exit !($HARV_RATE == 0)}"; then GEN="$GEN --no_harvest_all"; else GEN="$GEN --fixed_harvest_rate $HARV_RATE"; fi
EXTRA=""
[ "$ST" = ME ] && EXTRA="--use_decoupled_climate --use_maine_econ --use_v4_prod_mult --v4_prod_mult_strength 1.0"
RUNARGS="--n_sims 20 --cycles $CYCLES --baseline_year 2020 --baseline_window 5"
echo "CEM $ST $TAG mode=$MODE counties=${COUNTIES:-all} harv=$HARV_RATE rcp=${RCP:-baseline} cycles=$CYCLES engine=$ENGINE_SRC seed=${CEM_RNG_SEED:-unseeded} exclude=${CEM_EXCLUDE_PAIRS:+on} locale=$LC_COLLATE host=$(hostname -s) cpus=${CPUS:-${SLURM_CPUS_PER_TASK:-4}} $(date)" | tee RUN_SPEC.txt
Rscript run_projection.R --state "$ST" $RUNARGS --cores "${CPUS:-${SLURM_CPUS_PER_TASK:-4}}" --scenario_set bau \
  --tag "$TAG" $GEN $EXTRA 2>&1 | grep -v -E "LAT|LON|PLT_CN" > run.log
echo "rc=${PIPESTATUS[0]} $(date)" | tee -a RUN_SPEC.txt
ls -d output/${ST}_*_${TAG}
