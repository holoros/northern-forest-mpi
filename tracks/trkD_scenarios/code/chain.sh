#!/bin/bash
# usage: chain.sh SCEN ARM WORKERS
cd "$(dirname "$0")"
for s in ME NH VT MI WI MN; do python3 run_scen.py $s $1 $2 --workers $3 >> logs_$1_$2.log 2>&1 || echo "FAIL $s $(date -Is)" >> logs_$1_$2.log; done
echo CHAINDONE $(date -Is) >> logs_$1_$2.log
