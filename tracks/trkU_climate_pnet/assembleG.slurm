#!/bin/bash
#SBATCH --job-name=pnet_asmG
#SBATCH --time=00:30:00
#SBATCH --mem=8G
#SBATCH --cpus-per-task=1
#SBATCH --account=PUOM0008
#SBATCH --output=/users/PUOM0008/crsfaaron/logs/pnet_asmG_%j.out
#SBATCH --error=/users/PUOM0008/crsfaaron/logs/pnet_asmG_%j.err
python3 /users/PUOM0008/crsfaaron/_scripts/pnet2125/assemble_cellsG.py
K="-i $HOME/.ssh/TRANSFER_KEY -o BatchMode=yes"; D=USER@FIREBREATHER_HOST; F=/home/aaron/perseus_me/tracks/climate/release_pnet
ssh $K $D "mkdir -p $F" && scp -q $K /fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/assembled/cells_trajectories.csv /fs/scratch/PUOM0008/crsfaaron/perseus_pnet2125/assembled/cells_status.csv $D:$F/ && echo pushed
