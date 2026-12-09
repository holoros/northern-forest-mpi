# Maine statewide no harvest runs, OSM and AcadianGY (trkL)

Statewide 50 year no harvest trajectories for the Maine individual tree engines, copied from the run folders named in `results/statewide_noharvest_summary.csv`. All values are statewide totals of aboveground live dry biomass (Tg); no plot records are included. `summarize_statewide_noharvest.py` copies the five trajectory files and writes the summary.

| Engine | Run set | Start (Tg) | After 50 years (Tg) | Change |
|---|---|---|---|---|
| OSM | Maine v2.4 (`me_state`) | 762.43 | 1,334.94 | +75.1% |
| AcadianGY 14.1 | Maine v2.4 (`me_state`) | 762.43 | 963.45 | +26.4% |
| OSM | six state evaluation run (`ncasi_rc`) | 651.58 | 1,297.14 | +99.1% |
| AcadianGY 14.1 | six state evaluation run (`ncasi_rc`) | 651.58 | 949.38 | +45.7% |
| AcadianGY 14.3 | six state evaluation run (2006 start job) | 651.58 | 1,267.45 | +94.5% |

The two run sets start from different statewide stocks (762.43 and 651.58 Tg), and the reason for that difference has not been traced here, so compare engines within a run set. On the common 651.58 Tg start the three engines span +45.7% to +99.1%. The Maine v2.4 files also hold harvest scenarios (conservation, bau, intensive, biomass, perseus_rule); no 2.0% per year run exists for these engines. Each run is a single deterministic projection with no interval.
