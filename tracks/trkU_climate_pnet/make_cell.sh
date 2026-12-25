#!/bin/bash
# Addendum D4: assemble one statewide PnET cell. Usage: make_cell.sh RUN_DIR HARVEST CLIMTAG SEED DURATION THREADS MULT [SUBSAMPLE_S]
set -euo pipefail
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; RUN=$1; H=$2; CT=$3; SEED=$4; DUR=$5; TH=$6; M=$7; SS=${8:-1}
rm -rf $RUN; mkdir -p $RUN/output/biomass $RUN/output/harvest
for f in $B/inputs/$H/*; do b=$(basename $f); case $b in *_template.txt|INPUT_MD5.txt|PnETSpeciesParameters_ME.txt) ;; *) cp $f $RUN/ ;; esac; done
awk -v m=$M 'NR<=3 || NF<5 {print; next} {$2=sprintf("%.6g",$2*m); print}' OFS='\t' $B/inputs/$H/PnETSpeciesParameters_ME.txt > $RUN/PnETSpeciesParameters_ME.txt
for e in 58 59 82; do cp $B/climate/clim_${CT}_$e.txt $RUN/; done
sed "s/clim_ECO_\([0-9]*\)\.txt/clim_${CT}_\1.txt/" $B/inputs/$H/EcoregionParameters_template.txt > $RUN/EcoregionParameters.txt
sed "s/PARALLEL/$TH/" $B/inputs/$H/pnetsuccession_template.txt > $RUN/pnetsuccession.txt
sed -i "s/^Duration[[:space:]].*/Duration  $DUR/; s/^RandomNumberSeed[[:space:]].*/RandomNumberSeed   $SEED/" $RUN/scenario.txt
if [ "$SS" != 1 ]; then python3 /users/PUOM0008/crsfaaron/_scripts/pnet2125/subsample.py $RUN $SS; fi
(cd $RUN && md5sum $(ls -p | grep -v /) > INPUT_MD5.txt)
