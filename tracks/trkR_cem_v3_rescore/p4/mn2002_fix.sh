#!/bin/bash
# rerun MN 2002 (rc=137 on first pass), then re-extract MN, rebuild A8 shares, rescore MN. Aggregates only.
J=$HOME/jobs/cem_v3_score_p4_20261223; R=$HOME/perseus_me/ncasi_rc/runs; T=$HOME/jobs/cem_v3_treated_20261222; st=MN; O=$R/cem_v3/$st/restricted/treated
until grep -q ALL_DONE $J/post_p4.out; do sleep 60; done
mkdir -p $J/out_pre_mn2002; cp -a $J/out/MN $J/out_pre_mn2002/ 2>/dev/null
cd $T && env SHARED_NAME=cem_engine_shared_v3b CEM_CORES=1 CEM_EXCLUDE_SUBJECT_LOCATIONS=1 CEM_LOADMAX=40 bash cem_pairs_state_v3.sh $st treated $O 0 1 2002 > run3_MN_2002.log 2>&1
tail -1 $O/run_2002/RUN_SPEC.txt
grep -q '^rc=0' $O/run_2002/RUN_SPEC.txt || { echo "MN2002 STILL FAILING"; exit 1; }
( source $HOME/perseus_me/run/env.sh; export R_LIBS=$HOME/R/ncasi_s31_lib; cd $O
  Rscript $HOME/perseus_me/code/tools/v23_E/cem_pair_extract_v3.R --repo $HOME/perseus_me/code --converter engines/cem/ncasi_rc_patches/40_convert_cem_v3.R \
    --runs . --pairs lists/pairs_in.csv --state $st --fia_dir $HOME/restricted/ncasi-modeleval/fia_data_rc/$st --work $HOME/perseus_me/ncasi_rc/cem_work/grm \
    --donors MN,WI,MI,IA --glob "${st}_*_pair_%d" --arm cem_shared --out $O/extract 2>&1 | grep -v -E "PLT_CN|LAT|LON" > $J/logs/extract_MN_b.log )
source ~/perseus_me/run/env.sh
python - <<'PY'
import glob, pandas as pd
from pathlib import Path
R = Path.home() / "perseus_me/ncasi_rc/runs/cem_v3"; out = []
for st in ("ME","NH","VT","MI","WI","MN"):
    fs = sorted(glob.glob(str(R / st / "restricted/treated/run_*/h_match_diag.csv")))
    d = pd.concat([pd.read_csv(f, usecols=["fallback"]) for f in fs]); sm = pd.concat([pd.read_csv(f.replace("h_match_diag","h_match_summary")) for f in fs])
    out.append(dict(state=st, runs=len(fs), subject_conditions=len(d), fallback_untreated=int(d.fallback.sum()), fallback_share=round(float(d.fallback.mean()),4),
                    treated_match_share=round(1-float(d.fallback.mean()),4), a8_flag_mostly_untreated=bool((1-d.fallback.mean())<0.5),
                    same_location_matches=int(sm.same_location_matches.sum()), treated_pool_min=int(sm.treated_pool.min())))
D = pd.DataFrame(out); D.to_csv(R / "cem_a8_shares.csv", index=False); print(D.to_string(index=False))
PY
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TMPDIR=$J/restricted/tmp; umask 077; cd ~/perseus_me/tracks/multistate
python $J/score_cem_v3.py MN > $J/logs/score_MN_b.log 2>&1; echo "MN rescore rc=$?"; echo MNFIX_DONE $(date -Is)
