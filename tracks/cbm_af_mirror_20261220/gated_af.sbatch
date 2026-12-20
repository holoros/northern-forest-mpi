#!/bin/bash
#SBATCH --account=PUOM0008
#SBATCH --job-name=gatedaf
#SBATCH --partition=cpu
#SBATCH --nodes=1 --ntasks=1 --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=01:30:00
#SBATCH --array=0-2
#SBATCH --output=%x_%A_%a.out
ST=(MI MN WI); S=${ST[$SLURM_ARRAY_TASK_ID]}
cd ~/cbm_afmirror_20261220; set +u; source ~/cbm_maine/envs/libcbm/bin/activate; set -u
python gated_af.py $S 2>&1 | grep -v -i warn
