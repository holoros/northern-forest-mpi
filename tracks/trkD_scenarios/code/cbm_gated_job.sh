#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J trkB_gated
#SBATCH -t 03:00:00
#SBATCH -n 4
#SBATCH -o /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/logs/gated_%j.log
cd /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208
source /users/PUOM0008/crsfaaron/cbm_maine/envs/libcbm/bin/activate
for ST in wi mn mi nh vt me; do U=$(echo $ST | tr a-z A-Z)
 S=runs/trkB_$ST/engines/cbm_gated/sit
 [ -d $S ] || { echo "NOSIT $U"; continue; }
 python scripts/cbm_scen.py --repo repo --sit $S --db /users/PUOM0008/crsfaaron/cbm_states/states/$U/data/processed/cbm_defaults_$U.db --out out/cbm_gated_$U --state $U --engine cbm_gated 2>&1 | tail -8
done
# rerun cbm_af for states missing earlier
for ST in wi mn mi; do U=$(echo $ST | tr a-z A-Z)
 [ -f out/cbm_af_$U/traj_cbm_af_$U.csv ] && continue
 B=runs/trkB_$ST/engines/cbm_af/build; [ -d $B/sit ] || { echo "NOBUILD af $U"; continue; }
 python scripts/cbm_af_scen.py --repo repo --build $B --out out/cbm_af_$U --state $U 2>&1 | tail -8
done
