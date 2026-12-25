#!/bin/bash
# Addendum G2: one PnET-Succession cell per array task, 2025 to 2125, s = 8, Parallel 1, patched runtime. Tasks 0-29 m = 1.6, 30-59 m = 1.0 (cells.tsv order);
# 60-63: s = 4 reference checks (G1). Restartable: a complete cell is skipped.
set -uo pipefail
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; i=$SLURM_ARRAY_TASK_ID
if [ $i -lt 60 ]; then
  if [ $i -lt 30 ]; then M=1.6; else M=1.0; fi; SS=8
  read -r idx name harv tab seed <<< "$(awk -v i=$(( i % 30 )) '$1==i' $B/cells.tsv)"; R=$B/runs_s8/m$M/$name
else
  SS=4; case $i in 60) M=1.6; harv=no_harvest;; 61) M=1.6; harv=bau_fia_matched;; 62) M=1.0; harv=no_harvest;; 63) M=1.0; harv=bau_fia_matched;; esac
  tab=ref; seed=1234; name=ref_${harv}_s1234; R=$B/runs_s4/m$M/$name
fi
[ -z "${name:-}" ] && { echo "no cell for task $i"; exit 2; }
echo "task $i cell $name harvest $harv climate $tab seed $seed mult $M subsample $SS start $(date +%F_%T) host $(hostname)"
if grep -q 'Model run is complete' $R/Landis-log.txt 2>/dev/null; then echo "already complete"; exit 0; fi
mkdir -p $(dirname $R); bash $S/make_cell.sh $R $harv $tab $seed 100 1 $M $SS || exit 3
T0=$(date +%s); /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh $R scenario.txt > $R/landis_stdout.txt 2>&1
echo "LANDIS_EXIT=$? complete=$(grep -c 'Model run is complete' $R/Landis-log.txt) patchF=$(grep -c 'PATCH-F' $R/Landis-log.txt) seconds=$(( $(date +%s)-T0 )) end $(date +%F_%T)"
