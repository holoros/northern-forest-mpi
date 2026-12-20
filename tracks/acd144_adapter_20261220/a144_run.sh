#!/bin/bash
# A3 job body (sourced by the sbatch scripts). env: MODE=gate141|pilot|full  TAG  [LIMIT]  [KR]  [CHUNK]  [ACD144_CUT etc]
# gate141 runs the ORIGINAL engines/treelist/run_treelist.py (acd141, frozen repo) on the first LIMIT stands;
# pilot and full run code/run_treelist144.py (acd144 A0). Refuses to overwrite an existing output folder.
set -uo pipefail
A=/fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd144
RS=/fs/scratch/PUOM0008/crsfaaron/mmframe/perseus_me_runs/me_state
REPO=/fs/scratch/PUOM0008/crsfaaron/mmframe/t5_rerun
SCEN=config/scenarios/ma_06_scenarios_FROZEN_2026-10-19.yml; RID=me_state_9b48fdeb; FIA_AREA=121890.832863468
export TMPDIR=$A/work/tmp XDG_CACHE_HOME=$A/work/cache OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p $TMPDIR $XDG_CACHE_HOME $A/out/plot_values $A/out/stand_results $A/work/ckpt $A/work/audit
chmod 700 $A/out/plot_values $A/out/stand_results $A/work/ckpt $A/work/audit
module purge; module load gcc/12.3.0; module load gdal/3.7.3 geos/3.12.0 proj/9.2.1; module load R/4.5.2
source /fs/scratch/PUOM0008/crsfaaron/mmframe/core_runs/venv/bin/activate
cd $REPO
echo "start $(date -Iseconds) repo=$(git rev-parse --short HEAD) dirty=$(git status --short | wc -l) host=$(hostname -s) job=${SLURM_JOB_ID:-none} mode=$MODE tag=$TAG limit=${LIMIT:-0} kr=${KR:-NA} cuts=${ACD144_CUT:-NA}"
Rscript --version 2>&1 | head -1
D=$A/out/$TAG; [ -e $D ] && { echo "REFUSE $D exists"; exit 2; }
COMMON="--inv $RS/inventory --aoi $RS/aoi/aoi.json --host profiles/cardinal/host.yaml --scenarios $SCEN --perseus-rule 0.1,0.5 --perseus-seed 20261102 --seed 20261029 --workers ${SLURM_CPUS_PER_TASK:-8} --chunk ${CHUNK:-20} --horizon-executed --fia-matched $FIA_AREA"
[ -n "${LIMIT:-}" ] && COMMON="$COMMON --limit $LIMIT"
if [ "$MODE" = gate141 ]; then
  /usr/bin/time -v python3 engines/treelist/run_treelist.py --engine acd141 $COMMON --fia-matched-kr ${KR:?KR} --run-id ${RID}_a3gate_$TAG --out $D \
    --keep-plot-values $A/out/plot_values/$TAG --stand-results $A/out/stand_results/$TAG
else
  mkdir -p $A/work/ckpt/$TAG $A/work/audit/$TAG; chmod 700 $A/work/ckpt/$TAG $A/work/audit/$TAG
  export ACD144_MORT=${ACD144_MORT:-1} ACD144_CUT=${ACD144_CUT:-1} ACD144_DG=${ACD144_DG:-1} ACD144_DHT=${ACD144_DHT:-1} ACD144_LREF=${ACD144_LREF:-0}
  X="--engine acd144 --maps-dir $A/maps --ckpt-dir $A/work/ckpt/$TAG --audit-dir $A/work/audit/$TAG --run-id ${RID}_a3_$TAG --out $D --stand-results $A/out/stand_results/$TAG"
  if [ "$MODE" = pilot ]; then
    /usr/bin/time -v python3 $A/code/run_treelist144.py $COMMON $X --managements no_harvest --no-perseus --fia-matched-kr 1
  else
    /usr/bin/time -v python3 $A/code/run_treelist144.py $COMMON $X --fia-matched-kr ${KR:?KR} --keep-plot-values $A/out/plot_values/$TAG
  fi
fi
echo "end rc=$? $(date -Iseconds)"
