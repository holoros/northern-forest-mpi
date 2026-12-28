#!/bin/bash
#SBATCH --job-name=pnet_splitH
#SBATCH --time=03:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --array=0-13
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_splitH_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_splitH_%A_%a.err
# Addendum H (md5 032fcbf3b00b05bd19a50b1be9c9b712). Tasks 0-11 split cells (H1), 12-13 spin-up options (H2).
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; i=$SLURM_ARRAY_TASK_ID; RUNF=/fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh
TAGS=(MPIESM12HR_ssp245_climonly MPIESM12HR_ssp585_climonly UKESM10LL_ssp245_climonly UKESM10LL_ssp585_climonly ssp245_co2only ssp585_co2only)
if [ $i -lt 12 ]; then
  tab=${TAGS[$(( i / 2 ))]}; if [ $(( i % 2 )) = 0 ]; then harv=bau_fia_matched; else harv=no_harvest; fi; R=$B/runs_s8/m1.0/${tab}_${harv}_s1234
  echo "task $i $tab $harv start $(date +%F_%T)"; grep -q 'Model run is complete' $R/Landis-log.txt 2>/dev/null && { echo already complete; exit 0; }
  bash $S/make_cell.sh $R $harv $tab 1234 100 1 1.0 8 || exit 3
else
  if [ $i = 12 ]; then opt=SpinupLayersRescale; else opt=SpinupLayers; fi; R=$B/timing/checkH_ref_no_harvest_10y_s8_$opt
  echo "task $i spin-up $opt start $(date +%F_%T)"; bash $S/make_cell.sh $R no_harvest ref 1234 10 1 1.0 8 || exit 3
  sed -i "s/^InitialCommunitiesSpinup.*/InitialCommunitiesSpinup\t$opt/" $R/PnETGenericParameters_ME.txt; grep InitialCommunitiesSpinup $R/PnETGenericParameters_ME.txt
fi
T0=$(date +%s); timeout 10000 $RUNF $R scenario.txt > $R/landis_stdout.txt 2>&1
echo "LANDIS_EXIT=$? complete=$(grep -c 'Model run is complete' $R/Landis-log.txt) patchF=$(grep -c 'PATCH-F' $R/Landis-log.txt) warnings=$(grep -c 'could not initialize' $R/Landis-log.txt) seconds=$(( $(date +%s)-T0 )) end $(date +%F_%T)"
