# CEM v3 harvest pillar (P4), scorecard v5b, and AcadianGY 14.4 Maine rescore (23 Dec 2026)

Host firebreather (ifm-kershaw), queue fbq, 1 thread per job. Scorer ns_score.py imported unchanged (seed 20261103, 1,000 draws).

## CEM v3 treated runs and P4
- Runner: cem_pairs_state_v3.sh (PR 28), SET=treated, with CEM_EXCLUDE_SUBJECT_LOCATIONS=1 and CEM_LOADMAX=40.
- Engine copy cem_engine_shared_v3b: hook 32 (treated C5 donors) undoes the 1e6-per-pass subject_row offset that the v3
  matcher adds, so its row indexing works again (hook32_v3b.diff). The v3 engine itself is unchanged.
- 107 year-runs in six states, all rc=0 (MN 2002 was killed once, rc=137, and rerun: mn2002_fix.sh). Zero matches share
  the subject plot location (track H A9 hard check, not bypassed). cem_a8_shares.csv: treated match share 0.05 to 0.09,
  so CEM keeps the mostly untreated donors flag and stays out of every ensemble harvest score.
- wait_p4.sh, work_p4.sh: treated pair extract, A8 shares, rescore per state.
- data/fig1_scorecard_v5b.csv (md5 9c8e8ed43eb49216a29bf2af3e857b21): v5 with the cem and four ensemble
  rows read from the P4 rescore; 45 other rows identical to v5 (checked). Only the six cem rows change in value
  (fig1_scorecard_v5b_diff.csv): coverage 1.00 (ME, MI, WI, MN) and 0.60 (NH, VT); ensembles equal v5.

## AcadianGY 14.4, Maine (R3)
- driver_144.py, run_r3_144.sh: the 14.3 R3 driver with C2 (hold + fit, 7,510 pairs), C5, the C3 chain and P5 from the
  14.4 runs. C1 stand results and the P3 Bakuzis trajectory are CARRIED from 14.3 (no 14.4 run). Earlier CEM basis.
- acd144_R3_rows.csv: acd slot MPI 66.91 (63.37 to 70.20) vs 72.22 for 14.3; P4 63.71 vs 98.41. Shuffle max abs MPI 2.8e-13.
  The cause of the P4 change has not been examined.

Aggregates only: no plot-level records, coordinates or restricted inputs. Zenodo: draft 24357352, not published.
