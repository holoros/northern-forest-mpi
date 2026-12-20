#!/bin/bash
#SBATCH -A PUOM0008
#SBATCH -J s3gr
#SBATCH -N 1 -n 1 -c 1 --mem=8G
#SBATCH -t 00:30:00
#SBATCH -o s3gr.%j.out
cd ~/cbm_validate_20261219/prop
~/cbm_maine/envs/libcbm/bin/python s3_growth.py 2>&1 | grep -v -i warn
