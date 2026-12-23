# trkR: CEM v3 rescore and scorecard v5 (22 Dec 2026)

Host firebreather (ifm-kershaw), queue fbq, 1 thread per state. Scorer ns_score.py imported unchanged
(seed 20261103, 1,000 draws); score_cem_v3.py swaps only the CEM run root (runs/cem to runs/cem_v3).
Match: rule set a, common basis, view c5_net.

- data/fig1_scorecard_v5.csv: scorecard v4 with the cem row and the four ensemble rows (E_state, E_recal,
  E_plot, E_state_median) replaced per state from the CEM v3 rescore. 30 of 75 rows change; the other 45
  reproduce v4 exactly (checked). md5 24265511da03162370667c596eba3c0b.
- data/fig1_scorecard_v5_diff.csv: the 30 changed rows, old and new.
- CEM v3 has no treated (harvest) runs at this commit, so P4 is not evaluated and the CEM MPI is
  renormalized over the remaining pillars (coverage 0.85 in ME, MI, WI, MN; 0.45 in NH, VT). These CEM
  values are not comparable with v4. Treated v3 runs are in progress (23 Dec 2026).
- cem_pairs_state_v3.sh: one-cycle CEM runner on FIA pair t1 plots. Hindcast and treated runs must set
  CEM_EXCLUDE_SUBJECT_LOCATIONS=1 (same-location donor exclusion, default off).

No plot-level records, coordinates or restricted inputs are included. Zenodo: draft 24357352 to be
refreshed after the treated rescore.
