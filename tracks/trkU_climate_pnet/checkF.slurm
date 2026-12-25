#!/bin/bash
#SBATCH --job-name=pnet_checkF
#SBATCH --time=03:00:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=4
#SBATCH --account=PUOM0008
#SBATCH --array=0-2
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_checkF_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_checkF_%A_%a.err
# Addendum F2 (md5 a9fbcda2033adc2c04fc1889e0fa9b77), patched dll md5 74baee6559cb80c46bf9158dc5cb4075.
# 0, 1: C1 pairs m = 1.0 and 1.6 (must equal the unpatched _ns site values). 2: C2 s = 8 no_harvest 10-year reference cell.
S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; P=$B/restricted/pairs
case $SLURM_ARRAY_TASK_ID in
0|1) G=(1.0 1.6); m=${G[$SLURM_ARRAY_TASK_ID]}; bash $S/pair_runF.sh c2_b25 $m
     a=$(md5sum < $P/c2_b25_m${m}_ns/site_values.csv); b=$(md5sum < $P/c2_b25_m${m}_pF/site_values.csv); echo "C1 m=$m unpatched $a patched $b $([ "$a" = "$b" ] && echo IDENTICAL || echo DIFFERENT)"
     echo "PATCH-F lines: $(grep -c 'PATCH-F' $P/c2_b25_m${m}_pF/Landis-log.txt)";;
2)   SRC=$B/timing/p1_ref_no_harvest_10y_s8; RUN=$B/timing/checkF_ref_no_harvest_10y_s8; rm -rf $RUN; mkdir -p $RUN/output/biomass
     for f in build_summary.csv clim_ref_58.txt clim_ref_59.txt clim_ref_82.txt EcoregionParameters.txt ecoregions.tif ecoregions.txt initial-communities.tif initial-communities.csv output_biomass.txt PnETGenericParameters_ME.txt PnETSpeciesParameters_ME.txt pnetsuccession.txt scenario.txt species.txt subsample.json; do cp $SRC/$f $RUN/; done
     T0=$(date +%s); /usr/bin/time -v /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh $RUN scenario.txt > $RUN/landis_stdout.txt 2>$RUN/time.txt; echo RC=$? SECONDS=$(( $(date +%s)-T0 ))
     echo "warnings $(grep -c 'could not initialize' $RUN/Landis-log.txt) PATCH-F inner $(grep -c 'PATCH-F inner' $RUN/Landis-log.txt) outer $(grep -c 'PATCH-F outer' $RUN/Landis-log.txt)"
     grep -E "Maximum resident|Elapsed" $RUN/time.txt; grep -E "Current time|complete" $RUN/Landis-log.txt | tail -4; grep -a -i "error\|exception" $RUN/landis_stdout.txt | head -3;;
esac
