#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J acd144_full
#SBATCH -N 1 -n 1 -c 48
#SBATCH --mem=160G
#SBATCH -t 03:00:00
#SBATCH -o /fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd144/logs/full144_%j.out
export MODE=full TAG=acd144_bau2pct KR=1 CHUNK=20
source /fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd144/code/a144_run.sh
