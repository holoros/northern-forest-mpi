# Land value join for the harvest choice layer (track I)

Layer: Nolte (2020, PNAS) PLACES fair market value rasters (places_fmv_all and places_fmv_vacant, 480 m, EPSG:5070, values as distributed, read here as ln USD per ha; median at the pairs 8.49). Source archive: Dryad, places_fmv_pnas_dryad.zip.

Join: raster value at the public (fuzzed) FIA plot position of the earlier visit of each harvest pair (nolte_extract.py). 78,016 of 78,133 pairs receive a value. Coordinates are read and discarded; no plot level file is committed.

Test: leave one state out multinomial logit of harvest choice (none, partial, final) on ownership, relative density, volume, softwood share and elevation (M0), with the CONUS-HCS harvest probability (M1), land value (M10 all, M11 vacant), and both (M12, M13). 74,009 complete rows, six states, the same rows for every model. Paired differences use a plot bootstrap (300 draws).

Result: land value lowers held out log loss by 0.0033 (0.0026 to 0.0039) over M0 and by 0.0032 (0.0026 to 0.0037) when added to the HCS probability. Overall log loss: M0 0.3499, M1 0.3446, M10 0.3466, M12 0.3414. Mean absolute bias in predicted harvest rate across states falls from 31% (M1) to 28% (M12). By state the gain is in Maine, Minnesota and New Hampshire; Wisconsin is slightly worse and Michigan and Vermont are flat. Higher land value lowers the odds of a final harvest (coefficient -0.46 per ln unit in the full fit).

Caveats: fuzzed coordinates against a 480 m raster; the value surface predates most of the scored pairs' second visits only in part; land value also carries development pressure, so the coefficient is not a timber price effect. This is a layer test, not a promoted model.
