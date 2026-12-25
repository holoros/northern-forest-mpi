#!/bin/bash
#SBATCH --job-name=pnet_reproU
#SBATCH --time=00:20:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=4
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_reproU_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_reproU_%j.err
# Addendum F2 C1 follow-up: is the unpatched pair run reproducible run to run? Reruns the unpatched m = 1.0 pairs and compares with the stored _ns values.
S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; P=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/restricted/pairs
bash $S/pair_run.sh c2_b25 1.0 && rm -rf $P/c2_b25_m1.0_rerunU && mv $P/c2_b25_m1.0 $P/c2_b25_m1.0_rerunU
python3 - <<'PY'
import pandas as pd
P='/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/restricted/pairs'
a=pd.read_csv(f'{P}/c2_b25_m1.0_ns/site_values.csv'); b=pd.read_csv(f'{P}/c2_b25_m1.0_rerunU/site_values.csv'); c=pd.read_csv(f'{P}/c2_b25_m1.0_pF/site_values.csv')
for n,x,y in (('unpatched vs unpatched rerun',a,b),('unpatched rerun vs patched',b,c)):
    j=x.merge(y,on=['site_id','year'],suffixes=('_1','_2')); d=(j.B_gm2_1-j.B_gm2_2).abs(); s=j[j.year==5]
    print(n,'rows differing',int((d>0).sum()),'max abs',float(d.max()),'year5 sum ratio',float(s.B_gm2_2.sum()/s.B_gm2_1.sum()))
PY
