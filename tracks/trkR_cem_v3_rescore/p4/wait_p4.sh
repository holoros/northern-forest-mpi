#!/bin/bash
T=$HOME/jobs/cem_v3_treated_20261222; J=$HOME/jobs/cem_v3_score_p4_20261223
for s in ME NH VT MI WI MN; do until grep -q '"scoring"' $T/run3_$s.log 2>/dev/null; do sleep 120; done; done
~/bin/fbq run -t 1 -n cemv3_p4post -- bash $J/work_p4.sh
