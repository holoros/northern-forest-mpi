# Track E: Garcia type stand model as a scorable engine (preliminary)

`code/pull_pairs.R` and the `fit_*.R` scripts fit the stand model on 37,861 public FIADB remeasurement pairs in six states (height Chapman-Richards, log basal area growth, density self-thinning, time based mortality, tree level survival). The mortality fit returned k = 0 with convergence code 1.

`code/garcia_c2.R` wraps it as a projector with two fold cross fitting by plot location and scores net aboveground biomass growth on the common FIA pair set. `results/garcia_c2_summary.csv` gives the ratio of modeled to observed mean net growth (0.52 to 0.76) and points (0 in five states, 37.5 in Minnesota). These are not MPI scores: C1, P2, P3 and P5 are not run, the dominant height rule is the top quartile by diameter rather than crown class, and part of the shortfall may come from the log-log biomass mapping (not tested). Pair level rows stay on the server because they carry pair identifiers.
