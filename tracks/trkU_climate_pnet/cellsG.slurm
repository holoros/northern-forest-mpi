#!/bin/bash
#SBATCH --job-name=pnet_cellsG
#SBATCH --time=10:00:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --array=0-63
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_cellsG_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_cellsG_%A_%a.err
# Addendum G (md5 992b738f1a3a9b356a1fc79af564b92d): 60 cells at s = 8 plus 4 reference checks at s = 4.
bash /users/PUOM0008/crsfaaron/_scripts/pnet2125/run_cellG.sh
