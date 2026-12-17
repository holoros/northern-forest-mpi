# invpar

**Status:** framework only. Only the surrogate adapter is implemented and tested. Adapters for FVS, LANDIS-II and the other engines are templates, and no scored model in this study was calibrated with it.

Generalized inverse parameterization design: calibrates the surrogate adapter now; other engines need an adapter written. Calibrate an engine to FIA remeasurement
targets (gross growth, mortality, net growth, ingrowth per unit area per year) for any state,
and write the result as parameter registry rows.

Load without installing: `source("/home/aaron/jobs/param_registry_20261211/trackC/invpar/load.R")`.

Minimal use:

```r
adapter <- surrogate_adapter()                      # or your engine adapter
fit <- calibrate(adapter, state = "ME", data = "path/to/pack_dir_or_clusters.csv",
                 config = list(n_boot = 200))
print(fit)
rows <- as_registry_rows(fit)
write_registry(rows, "rows_trackC.csv")
```

Layout: `R/` code, `tests/test_recovery.R` headless recovery test (exit status 1 on failure),
`DESIGN.md` scope, checks, data rules and how to add a state or engine. Only base R, dplyr,
tibble, readr, tidyr (purrr not required). The real engine adapters (FVS) are not implemented.
