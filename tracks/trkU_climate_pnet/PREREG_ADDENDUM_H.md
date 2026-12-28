# PERSEUS-ME climate track: pre-registration addendum H (CO2 and climate split; spin-up options), 28 December 2026

Filed on OSC Cardinal (firebreather unreachable since 25 Dec 2026) before any value below existed. Extends addenda A to G (G md5 992b738f1a3a9b356a1fc79af564b92d). Aaron, 28 Dec 2026: use Cardinal and push forward.

H1. Split cells. Same model, patch, s = 8, Parallel 1, NoSpinup, published parameters (m = 1.0), seed 1234 (the seed range of an effect under addendum G was at most a few Tg C), both harvest rules, 2025 to 2125.
  climate-only: scenario Tmax, Tmin and Prec (MPI-ESM1-2-HR and UKESM1-0-LL x SSP2-4.5 and SSP5-8.5) with CO2 held at the reference value (8 cells).
  CO2-only: reference Tmax, Tmin and Prec with the scenario CO2 path (SSP2-4.5 and SSP5-8.5; the path does not depend on the GCM; 4 cells).
  Quantities: effect = cell minus reference (seed 1234, same harvest) at 2075 and 2125, in Tg C and percent; additivity residual = full effect minus (climate-only + CO2-only), reported.
H2. Spin-up options (diagnostic). The s = 8 no_harvest 10-year reference cell with InitialCommunitiesSpinup = SpinupLayersRescale and = SpinupLayers under the patched library. Reported: completes or not, forced exits, year-0 stock against the initial-communities stock (F5, 1 percent), biomass at years 5 and 10 against the NoSpinup cell. No climate cell is rerun with another spin-up option without a further addendum.
