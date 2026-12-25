#!/bin/bash
#SBATCH --job-name=pnet_checkFb
#SBATCH --time=01:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_checkFb_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_checkFb_%j.err
# Addendum F2 C2 for the harvest rule: s = 8 bau_fia_matched 10-year reference cell, m = 1.6, patched runtime.
S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125; RUN=$B/timing/checkF_ref_bau_fia_matched_10y_s8_m1.6
bash $S/make_cell.sh $RUN bau_fia_matched ref 1234 10 1 1.6 8 || exit 3
T0=$(date +%s); /usr/bin/time -v /fs/scratch/PUOM0008/crsfaaron/landis2/pnet_succ/bin/pnet_runF.sh $RUN scenario.txt > $RUN/landis_stdout.txt 2>$RUN/time.txt; echo RC=$? SECONDS=$(( $(date +%s)-T0 ))
echo "warnings $(grep -c 'could not initialize' $RUN/Landis-log.txt) PATCH-F $(grep -c 'PATCH-F' $RUN/Landis-log.txt)"; grep -E "Maximum resident|Elapsed" $RUN/time.txt; grep -E "Current time|complete" $RUN/Landis-log.txt | tail -4; grep -a -i "error\|exception" $RUN/landis_stdout.txt | head -3; ls $RUN/output/harvest | head -5
