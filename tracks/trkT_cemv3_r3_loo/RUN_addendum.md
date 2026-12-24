# trkT addendum (24 Dec 2026)

- driver_143_loo_cemv3.py: Maine leave one member out on the AcadianGY 14.3 basis (acd143_2006start_20261207/driver_loo.py) with the CEM slot read from runs/cem_v3. rows_R3_acd143_loo_cemv3.csv: E_state 76.03 (73.20 to 78.57), E_state without default FVS 69.61 (66.79 to 72.24), OSM 76.04; row-shuffle max abs MPI 2.1e-13. Host firebreather through fbq, one thread.
- make_graphical_abstract.py: the Zenodo graphical abstract builder, now reading data/fig1_scorecard_v5b.csv.
- AcadianGY 14.4 treated pairs: run_meta of the 14.3 and 14.4 treated runs is identical apart from the engine md5 (same pairs, site, ecoregion and SDImax maps, wrapper and switches). Build 14.4 carries a post-harvest hazard multiplier that is on by default; no run with it switched off was made.
