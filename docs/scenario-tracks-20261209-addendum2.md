# Second addendum (9 December 2026, afternoon)

- Maine individual tree engines, no harvest, 50 years, aboveground live biomass, from statewide runs that predate the scenario tracks: OSM +75% and AcadianGY 14.1 +26% (both from 762 Tg, 2025 start labels), AcadianGY 14.3 +95% (from 652 Tg on the 2006 evaluation frame, so its start differs). No 2.0% per year run exists for these engines.
- Land value stress test (tracks/trkI_nolte_landvalue): a row shuffled rerun reproduces the gain of land value over the harvest probability model exactly (log loss difference -0.00316), and a placebo with land value permuted within state gives no gain (+0.00004).
- Order safety: the scenario aggregation (tracks/trkD_scenarios/code/agg.py) uses drop_duplicates and first and last rows. All 24 long files have 0 duplicate stand-year rows and the per state tables are sorted by year, so the reported 2000 and 2100 volumes do not depend on row order.
- Pull requests 6 to 10 are merged; this file is on main from the next merge.
- Leave one member out on the AcadianGY 14.3 basis (tracks/trkJ_acd143_leave_one_out): the Maine ensemble without FVS scores 69.64 (66.81 to 72.24), below OSM at 76.04.
