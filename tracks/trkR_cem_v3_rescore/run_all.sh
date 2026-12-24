source ~/perseus_me/run/env.sh; J=$HOME/jobs/cem_v3_score_20261222; cd $J
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TMPDIR=$J/restricted/tmp; mkdir -p $TMPDIR; umask 077; cd ~/perseus_me/tracks/multistate
for S in ME NH VT MI WI MN; do t=$(date +%s); python $J/score_cem_v3.py $S > $J/logs/score_$S.log 2>&1; echo "$S rc=$? $(( $(date +%s)-t )) s"; done; echo ALL_DONE
