#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J cbm_mcsort2
#SBATCH -N 1 -n 1 -c 8 --mem=40G
#SBATCH -t 00:30:00
#SBATCH -o mcsort2.%j.out
cd ~/cbm_validate_20261219/prop
source ~/cbm_maine/envs/libcbm/bin/activate 2>/dev/null
~/cbm_maine/envs/libcbm/bin/python fix_mcsort2.py
