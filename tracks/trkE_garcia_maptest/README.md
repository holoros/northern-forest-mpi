# Garcia biomass mapping test

Question: is the Garcia C2 net growth shortfall (model over observed 0.52 to 0.76) in the stand dynamics or in the log-log biomass mapping?

Test: the biomass relation log(B) ~ log(BA) + log(H) + log(N) + softwood flag is cross fitted in two folds at time 1 and applied to the OBSERVED stand variables at both measurements, so the stand model plays no part. Pairs are limited to those whose fitting-pair interval matches the scored remeasurement period within 0.75 yr.

Result (maptest_matched_summary.csv): mapped change over observed net growth is 0.58 (ME), 0.63 (NH), 0.73 (VT), 0.71 (MI), 0.69 (WI), 0.65 (MN); over the observed change in plot biomass it is 0.70 to 0.81. The mapping alone reproduces most of the shortfall.

Caveats: stand variables are those of the fitting pairs, which differ in definition from the scored tree lists; New York had no matching pairs. Pair level rows stay on the server.
