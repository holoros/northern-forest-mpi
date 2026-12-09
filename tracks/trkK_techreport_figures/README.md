# Technical report figures (9 December 2026)

`make_figs.R` builds the four figures in the Northern Forest multi-model technical report from aggregate tables only (no plot coordinates, no per-parcel data). It was run headless on R with data.table, ggplot2 and patchwork, and writes 300 dpi PNG files.

| Figure | File | Source tables |
|---|---|---|
| 1 | `fig1_mpi_scorecard.png` | scorecard v3 headline rows (registered AcadianGY 14.1 basis) |
| 2 | `fig2_fvs_scenarios.png` | Track C `state_by_year_totals.csv` |
| 3 | `fig3_noharvest_50yr.png` | Track D scenario summary plus the Gompertz, yield curve and Maine statewide values in the report |
| 4 | `fig4_garcia_landvalue.png` | Garcia New York summary, mapping test summary, Nolte leave one state out table |

Figure 1 cells carry 95% bootstrap intervals. Figures 2 and 3 are single deterministic runs and show no interval. In Figure 3 the FVS rows are stem volume from 2000 to 2050 and the other engines use their own stock definition and start year. Input paths in the script are the firebreather job folders named in `docs/scenario-tracks-20261209.md`.
