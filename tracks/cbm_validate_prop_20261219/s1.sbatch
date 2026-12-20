#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J cbm_s1sweep
#SBATCH -N 1 -n 1 -c 8 --mem=40G
#SBATCH -t 01:00:00
#SBATCH -o s1sweep.%j.out
cd ~/cbm_validate_20261219/prop
source ~/cbm_maine/envs/libcbm/bin/activate 2>/dev/null
~/cbm_maine/envs/libcbm/bin/python s1_sweep.py
