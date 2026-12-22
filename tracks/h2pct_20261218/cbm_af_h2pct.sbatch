#!/bin/bash
#SBATCH --account=PUOM0008
#SBATCH --job-name=h2pct_cbmaf
#SBATCH --partition=cpu
#SBATCH --nodes=1 --ntasks=1 --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/fs/scratch/PUOM0008/crsfaaron/mmframe/h2pct_20261218/logs/cbmaf_%j.out
set -uo pipefail
H=/fs/scratch/PUOM0008/crsfaaron/mmframe/h2pct_20261218; R=/fs/scratch/PUOM0008/crsfaaron/mmframe/perseus_me_runs/me_state
cd /fs/scratch/PUOM0008/crsfaaron/mmframe/t5_rerun
set +u; source /users/PUOM0008/crsfaaron/cbm_maine/envs/libcbm/bin/activate; set -u
[ -e $H/out_cbm_af ] && { echo REFUSE; exit 2; }; mkdir -p $H/out_cbm_af
python $H/cbm_af_h2pct.py $R/engines/cbm_af/build $H/out_cbm_af 2>&1 | grep -v -E "Warning|warnings.warn"
echo "end rc=$? $(date -Iseconds)"
