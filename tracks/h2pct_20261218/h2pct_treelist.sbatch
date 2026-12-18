#!/bin/bash
#SBATCH --account=PUOM0008
#SBATCH --job-name=h2pct_tl
#SBATCH --partition=cpu
#SBATCH --nodes=1 --ntasks=1 --cpus-per-task=48
#SBATCH --mem=160G
#SBATCH --time=03:00:00
#SBATCH --array=0-2
#SBATCH --output=/fs/scratch/PUOM0008/crsfaaron/mmframe/h2pct_20261218/logs/h2pct_%A_%a.out
# Amendment H1 (harvest_2pct): 2.0 percent of forest area per year, frozen bau removal fractions (k_r = 1), Maine frozen design.
# Array: 0 osm, 1 acd141 (csi 14, as T5), 2 acd143 (A0 defaults, as acd143_c1 run). Only no_harvest plus the area targeted schedule.
set -uo pipefail
H=/fs/scratch/PUOM0008/crsfaaron/mmframe/h2pct_20261218
RS=/fs/scratch/PUOM0008/crsfaaron/mmframe/perseus_me_runs/me_state
REPO=/fs/scratch/PUOM0008/crsfaaron/mmframe/t5_rerun
A=/fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd143
SCEN=config/scenarios/ma_06_scenarios_FROZEN_2026-10-19.yml
AREA2=139649.0728149512      # 0.02 x 6,982,453.64074756 ha (frame_forest_area_ha of the T5 osm bau_fia_matched solution)
export TMPDIR=$H/tmp XDG_CACHE_HOME=$H/cache OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
module purge; module load gcc/12.3.0; module load gdal/3.7.3 geos/3.12.0 proj/9.2.1; module load R/4.5.2
source /fs/scratch/PUOM0008/crsfaaron/mmframe/core_runs/venv/bin/activate
cd $REPO
echo "start $(date -Iseconds) repo=$(git rev-parse --short HEAD) dirty=$(git status --short | wc -l) host=$(hostname -s) task=$SLURM_ARRAY_TASK_ID"
COMMON="--inv $RS/inventory --aoi $RS/aoi/aoi.json --host profiles/cardinal/host.yaml --scenarios $SCEN --seed 20261029 --workers ${SLURM_CPUS_PER_TASK:-8} --chunk 20 --horizon-executed --managements no_harvest --no-perseus --fia-matched $AREA2 --fia-matched-kr 1"
case $SLURM_ARRAY_TASK_ID in
 0) T=osm;    D=$H/out_osm;    [ -e $D ] && { echo REFUSE $D; exit 2; }
    python3 engines/treelist/run_treelist.py --engine osm $COMMON --run-id me_state_9b48fdeb_h2pct_osm --out $D;;
 1) T=acd141; D=$H/out_acd141; [ -e $D ] && { echo REFUSE $D; exit 2; }
    python3 engines/treelist/run_treelist.py --engine acd141 $COMMON --run-id me_state_9b48fdeb_h2pct_acd141 --out $D;;
 2) T=acd143; D=$H/out_acd143; [ -e $D ] && { echo REFUSE $D; exit 2; }
    mkdir -p $H/ckpt143 $H/audit143; chmod 700 $H/ckpt143 $H/audit143
    export ACD143_MORT=1 ACD143_CUT=1 ACD143_DG=1 ACD143_DHT=1 ACD143_LREF=0
    python3 $A/code/run_treelist143.py $COMMON --engine acd143 --maps-dir $A/maps --ckpt-dir $H/ckpt143 --audit-dir $H/audit143 --run-id me_state_9b48fdeb_h2pct_acd143 --out $D;;
esac
echo "end rc=$? $(date -Iseconds)"
