#!/usr/bin/env python3
"""Scorecard v5 and v5b: replace the cem row and the four ensemble rows of a prior scorecard, per state, with the rows of a
CEM v3 rescore (ns_scores.csv, rule set a, common basis, view c5_net). Every other row must stay identical (asserted).
usage: s1d_scorecard_cem_v3.py PRIOR.csv SCORES_DIR OUT.csv TAG
  v5 : fig1_scorecard_v4.csv  jobs/cem_v3_score_20261222/out     fig1_scorecard_v5.csv  "cem_v3 rescore 20261222"
  v5b: fig1_scorecard_v5.csv  jobs/cem_v3_score_p4_20261223/out  fig1_scorecard_v5b.csv "cem_v3 P4 rescore 20261223"
Writes OUT.csv and OUT_diff.csv (fig1_scorecard_v5.csv, fig1_scorecard_v5_diff.csv, fig1_scorecard_v5b.csv,
fig1_scorecard_v5b_diff.csv). v5b reproduces byte for byte. The archived v5 was built interactively on 22 Dec 2026: this script
reproduces its MPI, intervals, grades and coverage exactly and its pillar values to 1e-4, but v5 carried the notes and
P_rank1 columns over from v4 where this script reads them from the rescore, and its diff file has other column names.
v5b is the scorecard of record. Aggregates only."""
import hashlib, sys
from pathlib import Path
import numpy as np
import pandas as pd
prior, scores, out, tag = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
M = ["cem", "E_state", "E_recal", "E_plot", "E_state_median"]
mp = {"MPI": "MPI", "lo95": "MPI_lo95", "hi95": "MPI_hi95", "grade": "grade", "tier": "tier", "coverage": "coverage",
      "pillars_evaluated": "pillars_evaluated", "notes": "notes", "P_rank1": "P_rank1",
      "P4_C5net": "P4", "P4_C5net_lo95": "P4_lo95", "P4_C5net_hi95": "P4_hi95"}
for p in ("P1", "P2", "P3", "P5"):
    for s in ("", "_lo95", "_hi95"):
        mp[p + s] = p + s
num = [a for a in mp if a in ("MPI", "lo95", "hi95") or (a[:2] in ("P1", "P2", "P3", "P4", "P5") and a != "P_rank1")]
v0 = pd.read_csv(prior); v = v0.copy(); n = 0
for st in ("ME", "NH", "VT", "MI", "WI", "MN"):
    f = scores / st / "ns_scores.csv"; md = hashlib.md5(f.read_bytes()).hexdigest(); d = pd.read_csv(f)
    d = d[(d.rule_set == "a") & (d.basis == "common basis") & (d["view"] == "c5_net")].set_index("row")
    for m in M:
        i = v.index[(v.state == st) & (v.model == m)]; assert len(i) == 1, (st, m, len(i)); i = i[0]   # one row per state and model (key filter, asserted)
        for a, b in mp.items():
            x = d.loc[m, b]
            if a in num:
                x = float(np.round(x, 4)) if pd.notna(x) else np.nan
            v.loc[i, a] = x
        v.loc[i, "source"] = f"{tag} (ns_scores.csv md5 {md}); prior: " + str(v0.loc[i, "source"]).split("prior: ")[-1]
        n += 1
other = ~v.model.isin(M); assert v0[other].equals(v[other]) and n == 30
v.to_csv(out, index=False)
key = ["state", "model"]; a = v0.set_index(key); b = v.set_index(key)
D = pd.DataFrame({"MPI_prior": a.MPI, "MPI_new": b.MPI, "lo95_new": b.lo95, "hi95_new": b.hi95, "grade_prior": a.grade, "grade_new": b.grade,
                  "coverage_prior": a.coverage, "coverage_new": b.coverage, "P4_prior": a.P4_C5net, "P4_new": b.P4_C5net, "pillars_new": b.pillars_evaluated})
D = D[D.index.get_level_values("model").isin(M)]; D["delta"] = (D.MPI_new - D.MPI_prior).round(2)
D.round(2).to_csv(out.replace(".csv", "_diff.csv"))
print("rows", len(v), "replaced", n, "others identical", int(other.sum()))
