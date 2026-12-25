#!/bin/bash
#SBATCH --job-name=pnet_initdiag2
#SBATCH --time=01:00:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_initdiag2_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_initdiag2_%j.err
# Addendum E1 trace (24 Dec 2026): s=8 no_harvest 10-year reference cell with one initial community per active cell. Diagnostic and timing only.
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; SRC=$B/timing/p1_ref_no_harvest_10y_s8; RUN=$B/timing/diag_init_uniq_s8; rm -rf $RUN; mkdir -p $RUN/output/biomass
for f in build_summary.csv clim_ref_58.txt clim_ref_59.txt clim_ref_82.txt EcoregionParameters.txt ecoregions.tif ecoregions.txt initial-communities.tif initial-communities.csv output_biomass.txt PnETGenericParameters_ME.txt PnETSpeciesParameters_ME.txt pnetsuccession.txt scenario.txt species.txt; do cp $SRC/$f $RUN/; done
python3 /users/PUOM0008/crsfaaron/_scripts/pnet2125/uniq_ic.py $RUN || exit 1
T0=$(date +%s); timeout 3000 /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_run.sh $RUN scenario.txt > $RUN/landis_stdout.txt 2>&1; echo RC=$? SECONDS=$(( $(date +%s)-T0 ))
echo "warnings: $(grep -c 'could not initialize' $RUN/Landis-log.txt)"; grep -E "Current time|complete" $RUN/Landis-log.txt | tail -4; grep -a -i "error\|exception" $RUN/landis_stdout.txt | head -3; tail -2 $RUN/Landis-log.txt | cut -c1-200
