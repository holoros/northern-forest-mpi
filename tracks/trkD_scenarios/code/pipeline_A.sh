#!/bin/bash
cd "$(dirname "$0")"
until grep -q CHAINDONE logs_NOH_recal.log 2>/dev/null; do sleep 120; done
python3 mk_schedule.py > schedule.log 2>&1
./chain.sh HCM2 recal 5
python3 agg.py > agg_A.log 2>&1
echo PIPEA_DONE $(date -Is) >> pipeline.log
