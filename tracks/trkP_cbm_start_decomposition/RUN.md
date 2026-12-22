# Maine CBM start stock decomposition

Status: diagnostic only, not a model result.

Question: why do the earlier Maine FIA yield curves start CBM below the FIA aggregate aboveground biomass (AGB)? The table separates the area by age structure from the curve level.

Method: TreeMap 2020 area (ha) by ecoregion, forest type and 5 yr stand age class (6.77 Mha) is the common frame. AGB per hectare is read three ways for each cell: TreeMap's own value, the older ME.AGB curves, and the October 2026 FIA generic mean curves (ALL ecoregion sections, forest type groups). Area weighted means are in results_cbm_start_decomposition.csv.

Result (Mg ha-1, all types): TreeMap 82.8; older ME.AGB curves 73.0; October FIA mean curves 107.6. FIA aggregate AGB per hectare is 103.8 (2016 to 2020) and 109.4 (2021 to 2025). Age structure is therefore not the cause; the older curves sit about 30 Mg ha-1 low.

Assumptions: forest type to curve group mapping is ours (SF 121 to 127; WRPH 101 to 105, 167, 381, 384; OAK 400 to 599; EAC 700 to 799; AB 900 to 905; MBB for the rest). ALL sections curves are used because TreeMap ecoregions do not map to the curve sections. October curves come from harvest free plots, so they lean high for a managed landscape. Stand age is capped at 250 yr.

Inputs (not included): TreeMap.2020.sum.csv, ME_AGBYieldTable_wide.csv, 2026-10-15_maine-fia-agb-yield-curves_DRAFT.xlsx. Aggregates only; no plot identifiers or coordinates.

Run: python3 -I cbm_start_decomposition.py TREEMAP_SUM_CSV OLD_CURVES_WIDE_CSV OCT_CURVES_XLSX OUT_CSV. Zenodo: not applicable, diagnostic.
Script md5: cbm_start_decomposition.py 67648e350339bf01843ec836c142b862.
