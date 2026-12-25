#!/bin/bash
# Addendum D2/D3: 5-year PnET-Succession run of a PERSEUS-ME pair build (C2 or C5), reference climate, seed 1234, FolN x MULT.
# Usage: pair_run.sh BUILD_NAME MULT    (BUILD_NAME in c2_b25 | c5_cut | c5_nocut)
set -uo pipefail; umask 077
B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; R=$B/restricted; S=$B/inputs/no_harvest; BN=$1; M=$2
BLD=$R/builds/$BN; RUN=$R/pairs/${BN}_m${M}_pF; rm -rf $RUN; mkdir -p $RUN/output/biomass
cp $BLD/ecoregions.tif $BLD/initial-communities.tif $BLD/build_summary.csv $RUN/
awk -F, 'NR==1 || $2!="HICK"' $BLD/initial-communities.csv > $RUN/initial-communities.csv
cp $S/species.txt $S/PnETGenericParameters_ME.txt $RUN/
python3 /users/PUOM0008/crsfaaron/_scripts/pnet2125/fix_hick.py $RUN $BLD/initial-communities.csv
awk -v m=$M 'NR<=3 || NF<5 {print; next} {$2=sprintf("%.6g",$2*m); print}' OFS='\t' $S/PnETSpeciesParameters_ME.txt > $RUN/PnETSpeciesParameters_ME.txt
ECOS=$(awk -F, 'NR>1{print $1}' $BLD/active_cells_by_ecoregion.csv | tr '\n' ' ')
{ printf 'LandisData\t"Ecoregions"\n\n>>Active\tMapCode\tName\tDescription\nno\t0\tnodata\t"non-forest"\n'
  for e in 58 59 82; do a=no; for x in $ECOS; do [ "$x" = "$e" ] && a=yes; done; [ $a = yes ] && printf 'yes\t%s\t%s\t"%s"\n' $e $e $e; done; } > $RUN/ecoregions.txt
{ head -3 $S/EcoregionParameters_template.txt; for e in $ECOS; do grep -P "^$e\t" $S/EcoregionParameters_template.txt | sed "s/clim_ECO_$e.txt/clim_ref_$e.txt/"; done; } > $RUN/EcoregionParameters.txt
for e in $ECOS; do cp $B/climate/clim_ref_$e.txt $RUN/; done
sed 's/^Parallel .*/Parallel 4/' $S/pnetsuccession_template.txt > $RUN/pnetsuccession.txt
SPP=$(awk 'NF>=8 && $1 !~ /^>>/ && $1!="LandisData"{print $1}' $RUN/species.txt)
{ echo 'LandisData  "Output Biomass"'; echo 'Timestep   5'; echo 'MakeTable  yes'; f=1; for s in $SPP; do if [ $f = 1 ]; then echo "Species  $s"; f=0; else echo "         $s"; fi; done
  echo 'MapNames   output/biomass/biomass-{species}-{timestep}.tif'; } > $RUN/output_biomass.txt
CELL=$(awk -F, 'NR==2{printf "%d", $2+0.5}' $BLD/build_summary.csv)
printf 'LandisData  Scenario\nDuration  5\nSpecies   ./species.txt\nEcoregions      ./ecoregions.txt\nEcoregionsMap   ./ecoregions.tif\nCellLength  %s\n"PnET-Succession"  pnetsuccession.txt\n"Output Biomass"      output_biomass.txt\nRandomNumberSeed   1234\n' $CELL > $RUN/scenario.txt
(cd $RUN && md5sum $(ls -p | grep -v /) > INPUT_MD5.txt)
T0=$(date +%s); /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh $RUN scenario.txt > $RUN/landis_stdout.txt 2>&1; RC=$?
echo "build=$BN mult=$M rc=$RC seconds=$(( $(date +%s)-T0 )) complete=$(grep -c 'Model run is complete' $RUN/Landis-log.txt 2>/dev/null)" | tee $RUN/RUN_SPEC.txt
python3 /users/PUOM0008/crsfaaron/_scripts/pnet2125/extract_sites.py $RUN $BLD $RUN/site_values.csv
