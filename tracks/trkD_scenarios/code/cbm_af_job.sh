#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J trkB_af
#SBATCH -t 02:00:00
#SBATCH -n 4
#SBATCH -o /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/logs/af_%j.log
cd /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208
source /users/PUOM0008/crsfaaron/cbm_maine/envs/libcbm/bin/activate
for ST in wi mn mi; do U=$(echo $ST | tr a-z A-Z)
 B=runs/trkB_$ST/engines/cbm_af/build
 [ -d $B/sit ] || { echo "no build $ST"; continue; }
 python scripts/cbm_af_scen.py --repo repo --build $B --out out/cbm_af_$U --state $U 2>&1 | tail -15
done
