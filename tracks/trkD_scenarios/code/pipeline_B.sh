#!/bin/bash
cd "$(dirname "$0")"
until [ -s schedule_MN.csv ]; do sleep 120; done
until grep -q CHAINDONE logs_NOH_default.log 2>/dev/null; do sleep 120; done
./chain.sh HCM2 default 3
python3 agg.py > agg_B.log 2>&1
echo PIPEB_DONE $(date -Is) >> pipeline.log
