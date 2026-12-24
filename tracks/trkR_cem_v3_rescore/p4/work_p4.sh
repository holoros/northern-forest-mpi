#!/bin/bash
# CEM v3 P4 chain, 23 Dec 2026: wait for six treated runs, extract treated pair rows, A8 shares, rescore. Aggregates only.
J=$HOME/jobs/cem_v3_score_p4_20261223; R=$HOME/perseus_me/ncasi_rc/runs; T=$HOME/jobs/cem_v3_treated_20261222
declare -A DON=( [ME]=ME,NH,VT,NY,MA,CT,RI [NH]=NH,ME,VT,MA,CT [VT]=VT,NH,NY,MA,ME [WI]=WI,MN,MI,IA,IL [MN]=MN,WI,MI,IA [MI]=MI,WI,MN,OH,IN )
for st in ME NH VT MI WI MN; do O=$R/cem_v3/$st/restricted/treated; nf=$(grep -L "^rc=0" $O/run_*/RUN_SPEC.txt | wc -l)
  ( source $HOME/perseus_me/run/env.sh; export R_LIBS=$HOME/R/ncasi_s31_lib; cd $O
    Rscript $HOME/perseus_me/code/tools/v23_E/cem_pair_extract_v3.R --repo $HOME/perseus_me/code --converter engines/cem/ncasi_rc_patches/40_convert_cem_v3.R \
      --runs . --pairs lists/pairs_in.csv --state $st --fia_dir $HOME/restricted/ncasi-modeleval/fia_data_rc/$st --work $HOME/perseus_me/ncasi_rc/cem_work/grm \
      --donors ${DON[$st]} --glob "${st}_*_pair_%d" --arm cem_shared --out $O/extract 2>&1 | grep -v -E "PLT_CN|LAT|LON" > $J/logs/extract_$st.log )
  echo "$st failed_years=$nf extract=$([ -s $O/extract/pair_rows.csv ] && wc -l < $O/extract/pair_rows.csv || echo NONE)"; done
source ~/perseus_me/run/env.sh
python - <<'PY'
import glob, pandas as pd
from pathlib import Path
R = Path.home() / "perseus_me/ncasi_rc/runs/cem_v3"; out = []
for st in ("ME","NH","VT","MI","WI","MN"):
    fs = sorted(glob.glob(str(R / st / "restricted/treated/run_*/h_match_diag.csv")))
    if not fs: continue
    d = pd.concat([pd.read_csv(f, usecols=["fallback"]) for f in fs]); sm = pd.concat([pd.read_csv(f.replace("h_match_diag","h_match_summary")) for f in fs])
    out.append(dict(state=st, runs=len(fs), subject_conditions=len(d), fallback_untreated=int(d.fallback.sum()), fallback_share=round(float(d.fallback.mean()),4),
                    treated_match_share=round(1-float(d.fallback.mean()),4), a8_flag_mostly_untreated=bool((1-d.fallback.mean())<0.5),
                    same_location_matches=int(sm.same_location_matches.sum()), treated_pool_min=int(sm.treated_pool.min())))
D = pd.DataFrame(out); D.to_csv(R / "cem_a8_shares.csv", index=False); print(D.to_string(index=False))
PY
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TMPDIR=$J/restricted/tmp; mkdir -p $TMPDIR; umask 077; cd ~/perseus_me/tracks/multistate
for S in ME NH VT MI WI MN; do python $J/score_cem_v3.py $S > $J/logs/score_$S.log 2>&1; echo "$S score rc=$?"; done; echo ALL_DONE $(date -Is)
