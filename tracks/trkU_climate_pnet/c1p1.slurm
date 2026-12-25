#!/bin/bash
#SBATCH --job-name=pnet_c1p1
#SBATCH --time=00:40:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_c1p1_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_c1p1_%j.err
# Addendum F2 C1 with Parallel 1 (DF1): unpatched twice and patched once, m = 1.6, single thread; exact equality expected if the single-thread run is deterministic.
S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; P=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/restricted/pairs; m=1.6
[ -d $P/c2_b25_m${m}_pF ] && rm -rf $P/c2_b25_m${m}_pF4 && mv $P/c2_b25_m${m}_pF $P/c2_b25_m${m}_pF4
for r in a b; do bash $S/pair_run_p1.sh c2_b25 $m && rm -rf $P/c2_b25_m${m}_U1$r && mv $P/c2_b25_m$m $P/c2_b25_m${m}_U1$r; done
bash $S/pair_runF_p1.sh c2_b25 $m && rm -rf $P/c2_b25_m${m}_F1 && mv $P/c2_b25_m${m}_pF $P/c2_b25_m${m}_F1 && mv $P/c2_b25_m${m}_pF4 $P/c2_b25_m${m}_pF
md5sum $P/c2_b25_m${m}_U1a/site_values.csv $P/c2_b25_m${m}_U1b/site_values.csv $P/c2_b25_m${m}_F1/site_values.csv | cut -c1-32
echo "PATCH-F lines $(grep -c PATCH-F $P/c2_b25_m${m}_F1/Landis-log.txt)"
