#!/bin/bash
#SBATCH --job-name=pnet_cellsI
#SBATCH --time=03:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --array=0-29
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_cellsI_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_cellsI_%A_%a.err
# Addendum I (md5 6cb4837a7882e4c74dec178c0f7fdda8). 5 climates x 2 harvests x 3 seeds, SpinupLayers.
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; i=$SLURM_ARRAY_TASK_ID; RUNF=/fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh
CL=(ref MPIESM12HR_ssp245 MPIESM12HR_ssp585 UKESM10LL_ssp245 UKESM10LL_ssp585); HV=(bau_fia_matched no_harvest); SD=(1234 2234 3234)
c=${CL[$(( i / 6 ))]}; h=${HV[$(( (i / 3) % 2 ))]}; s=${SD[$(( i % 3 ))]}; R=$B/runs_s8_spl/m1.0/${c}_${h}_s$s
echo "task $i $c $h $s start $(date +%F_%T)"; grep -q 'Model run is complete' $R/Landis-log.txt 2>/dev/null && { echo already complete; exit 0; }
mkdir -p $B/runs_s8_spl/m1.0; bash $S/make_cell.sh $R $h $c $s 100 1 1.0 8 || exit 3
sed -i "s/^InitialCommunitiesSpinup.*/InitialCommunitiesSpinup\tSpinupLayers/" $R/PnETGenericParameters_ME.txt; grep InitialCommunitiesSpinup $R/PnETGenericParameters_ME.txt
T0=$(date +%s); timeout 10000 $RUNF $R scenario.txt > $R/landis_stdout.txt 2>&1
echo "LANDIS_EXIT=$? complete=$(grep -c 'Model run is complete' $R/Landis-log.txt) patchF=$(grep -c 'PATCH-F' $R/Landis-log.txt) seconds=$(( $(date +%s)-T0 )) end $(date +%F_%T)"
