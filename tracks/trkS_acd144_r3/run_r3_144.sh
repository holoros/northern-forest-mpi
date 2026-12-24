#!/bin/bash
J=$HOME/jobs/acd144_sixstate_20261222; cd $J; mkdir -p out logs
bash code/series.sh acd143 $J/restricted/p5_pv/acd143__acd_v143_A0__no_harvest.parquet $J/p5_out > logs/series_p5.log 2>&1 || { echo "STOP series"; exit 1; }
source ~/perseus_me/run/env.sh >/dev/null 2>&1; export OMP_NUM_THREADS=1 TMPDIR=$J/restricted/tmp; unset RC_REGISTER; cd ~/perseus_me/tracks/multistate; umask 077
python $J/driver_144.py R3 --shuffle > $J/logs/R3.log 2>&1; echo "R3 rc=$?"; echo "DONE $(date -Is)"
