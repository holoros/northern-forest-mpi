#!/bin/bash
#SBATCH --job-name=pnet_initdiag
#SBATCH --time=00:30:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --array=0-2
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_initdiag_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_initdiag_%A_%a.err
# Diagnostic (24 Dec 2026): does the NoSpinup initialization stall (DP4, DP5) come from very small cohorts? s=8 no_harvest 10-year reference cell.
# 0 control (inputs unchanged), 1 cohorts under 5 g m-2 dropped, 2 cohorts under 25 g m-2 dropped. 20 minute cap per run; diagnostic only, no result is released.
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; SRC=$B/timing/p1_ref_no_harvest_10y_s8
T=(0 5 25); th=${T[$SLURM_ARRAY_TASK_ID]}; RUN=$B/timing/diag_init_drop$th; rm -rf $RUN; mkdir -p $RUN/output/biomass
for f in build_summary.csv clim_ref_58.txt clim_ref_59.txt clim_ref_82.txt EcoregionParameters.txt ecoregions.tif ecoregions.txt initial-communities.tif output_biomass.txt PnETGenericParameters_ME.txt PnETSpeciesParameters_ME.txt pnetsuccession.txt scenario.txt species.txt; do cp $SRC/$f $RUN/; done
awk -F, -v th=$th 'NR==1 || $4>=th' $SRC/initial-communities.csv > $RUN/initial-communities.csv
awk -F, -v th=$th 'NR>1{n++; b+=$4; if($4<th){t++; tb+=$4}} END{printf "threshold %s rows %d dropped_rows %d dropped_biomass_share %.6f\n", th, n, t, tb/b}' $SRC/initial-communities.csv
# a community left with no cohort keeps its map code; count them
awk -F, 'NR>1{print $1}' $SRC/initial-communities.csv | sort -u > $RUN/_all.txt; awk -F, 'NR>1{print $1}' $RUN/initial-communities.csv | sort -u > $RUN/_kept.txt; echo "communities emptied: $(comm -23 $RUN/_all.txt $RUN/_kept.txt | wc -l)"
T0=$(date +%s); timeout 1200 /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_run.sh $RUN scenario.txt > $RUN/landis_stdout.txt 2>&1; echo RC=$? SECONDS=$(( $(date +%s)-T0 ))
echo "warnings: $(grep -c 'could not initialize' $RUN/Landis-log.txt)"; grep -E "Current time|complete" $RUN/Landis-log.txt | tail -3; grep -a -i "error\|exception" $RUN/landis_stdout.txt | head -3; tail -2 $RUN/Landis-log.txt | cut -c1-200
