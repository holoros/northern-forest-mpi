#!/bin/bash
#SBATCH --job-name=pnet_splitJ
#SBATCH --time=03:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --array=0-11
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_splitJ_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_splitJ_%A_%a.err
# Addendum J (md5 5e699db63d41deb4aaf800024d377905). 6 split climates x 2 harvests, seed 1234, SpinupLayers.
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; i=$SLURM_ARRAY_TASK_ID; RUNF=/fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh
CL=(MPIESM12HR_ssp245_climonly MPIESM12HR_ssp585_climonly UKESM10LL_ssp245_climonly UKESM10LL_ssp585_climonly ssp245_co2only ssp585_co2only); HV=(bau_fia_matched no_harvest)
c=${CL[$(( i / 2 ))]}; h=${HV[$(( i % 2 ))]}; s=1234; R=$B/runs_s8_spl/m1.0/${c}_${h}_s$s
echo "task $i $c $h $s start $(date +%F_%T)"; grep -q 'Model run is complete' $R/Landis-log.txt 2>/dev/null && { echo already complete; exit 0; }
mkdir -p $B/runs_s8_spl/m1.0; bash $S/make_cell.sh $R $h $c $s 100 1 1.0 8 || exit 3
sed -i "s/^InitialCommunitiesSpinup.*/InitialCommunitiesSpinup\tSpinupLayers/" $R/PnETGenericParameters_ME.txt; grep InitialCommunitiesSpinup $R/PnETGenericParameters_ME.txt
T0=$(date +%s); timeout 10000 $RUNF $R scenario.txt > $R/landis_stdout.txt 2>&1
echo "LANDIS_EXIT=$? complete=$(grep -c 'Model run is complete' $R/Landis-log.txt) patchF=$(grep -c 'PATCH-F' $R/Landis-log.txt) seconds=$(( $(date +%s)-T0 )) end $(date +%F_%T)"
