#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J acd144_pilot
#SBATCH -N 1 -n 1 -c 8
#SBATCH --mem=32G
#SBATCH -t 01:00:00
#SBATCH -o /fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd144/logs/pilot144_%j.out
export MODE=pilot TAG=pilot144_n60 LIMIT=60 CHUNK=10
source /fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd144/code/a144_run.sh
