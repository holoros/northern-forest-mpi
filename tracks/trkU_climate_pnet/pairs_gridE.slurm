#!/bin/bash
#SBATCH --job-name=pnet_pairsE
#SBATCH --time=00:30:00
#SBATCH --mem=16G
#SBATCH --cpus-per-task=4
#SBATCH --account=PUOM0008
#SBATCH --array=0-5
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_pairsE_%A_%a.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_pairsE_%A_%a.err
# Addendum E2 (md5 ed9632a864ad72e21fedb598ba808916): C2 pairs, NoSpinup, FolN multiplier grid extended to 1.5..2.0.
S=/users/PUOM0008/crsfaaron/_scripts/pnet2125; B=/fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/restricted/pairs
G=(1.5 1.6 1.7 1.8 1.9 2.0); m=${G[$SLURM_ARRAY_TASK_ID]}; b=c2_b25
bash $S/pair_run.sh $b $m && rm -rf $B/${b}_m${m}_ns && mv $B/${b}_m${m} $B/${b}_m${m}_ns
